import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import { installFakeApi } from "../test/fakeApi";
import type { FakeApi } from "../test/fakeApi";
import { ChatView } from "./ChatView";

let api: FakeApi | null = null;

afterEach(() => {
  api?.restore();
  api = null;
});

function renderChat() {
  const onModelChanged = vi.fn();
  render(<ChatView onModelChanged={onModelChanged} />);
  return { onModelChanged };
}

describe("ChatView", () => {
  it("streams an answer and reloads the saved thread", async () => {
    api = installFakeApi();
    const user = userEvent.setup();
    renderChat();

    await screen.findByText("First thread");
    await user.type(screen.getByLabelText("Message"), "hello there");
    await user.click(screen.getByRole("button", { name: "Send" }));

    await screen.findByText(/Hello from the fake model/);
    await screen.findByText(/Saved · fake-1/);
    expect(screen.getByText("hello there")).toBeInTheDocument();
    // Ask is the default mode, so no tool run was started.
    expect(api?.agentCalls).toEqual([]);
  });

  it("runs a turn with tools in Assist mode", async () => {
    api = installFakeApi({ agentAnswer: "Wrote notes.md." });
    const user = userEvent.setup();
    renderChat();

    await user.click(await screen.findByRole("button", { name: "Assist" }));
    await user.type(screen.getByLabelText("Message"), "write notes");
    await user.click(screen.getByRole("button", { name: "Send" }));

    await screen.findByText("Wrote notes.md.");
    expect(api?.agentCalls).toEqual(["write notes"]);
    expect(api?.agentModes).toEqual(["assist"]);
  });

  it("stops a tool run that is waiting for approval", async () => {
    api = installFakeApi({ hold: true });
    const user = userEvent.setup();
    renderChat();

    await user.click(await screen.findByRole("button", { name: "Assist" }));
    await user.type(screen.getByLabelText("Message"), "write notes");
    await user.click(screen.getByRole("button", { name: "Send" }));

    const stop = await screen.findByRole("button", { name: "Stop" });
    await waitFor(() => expect(stop).not.toBeDisabled());
    await user.click(stop);

    await waitFor(() => expect(api?.stopCalls).toEqual(["run-agent"]));
    await screen.findByText(/Stopped · nothing ran/);
  });

  it("shows the documents an answer cited", async () => {
    api = installFakeApi({
      citations: [
        { document_id: "d1", document: "orion.pdf", page: 3, text: "Orion launches in March." },
      ],
    });
    const user = userEvent.setup();
    renderChat();

    await user.type(screen.getByLabelText("Message"), "when does Orion launch?");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect((await screen.findAllByText("orion.pdf")).length).toBeGreaterThan(0);
    expect(screen.getAllByText(", page 3").length).toBeGreaterThan(0);
  });

  it("runs a research turn and shows its source links", async () => {
    api = installFakeApi();
    const user = userEvent.setup();
    renderChat();

    await user.click(await screen.findByRole("button", { name: "Research" }));
    await user.type(screen.getByLabelText("Message"), "how does http caching work");
    await user.click(screen.getByRole("button", { name: "Send" }));

    const link = await screen.findByRole("link", { name: "HTTP caching guide" });
    expect(link).toHaveAttribute("href", "https://example.org/guides/http-caching");
    await screen.findByText(/A cache stores a response/);
    expect(api?.researchCalls).toEqual(["how does http caching work"]);
    expect(api?.agentCalls).toEqual([]);
  });

  it("stops a run and keeps only what was shown", async () => {
    api = installFakeApi({ reply: "one two three four five six seven eight", hold: true });
    const user = userEvent.setup();
    renderChat();

    await user.type(screen.getByLabelText("Message"), "tell me a story");
    await user.click(screen.getByRole("button", { name: "Send" }));

    await screen.findByText(/^one/);
    await user.click(screen.getByRole("button", { name: "Stop" }));

    await waitFor(() => expect(api?.stopCalls).toEqual(["run-1"]));
    await screen.findByText(/Stopped/);
    expect(screen.queryByText(/two/)).not.toBeInTheDocument();
    expect(screen.getByText("stopped")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Stop" })).not.toBeInTheDocument();
  });

  it("shows the approval pose while a tool call waits", async () => {
    api = installFakeApi({
      approvals: [
        {
          id: "a1",
          tool: "create_file",
          risk: "write",
          summary: '{"path":"notes.md"}',
          status: "pending",
          requested_at: "2026-12-12T10:00:00+00:00",
          expires_at: "2099-12-12T10:05:00+00:00",
          decided_by: "",
        },
      ],
    });
    renderChat();

    expect(await screen.findByText("Needs approval")).toBeInTheDocument();
    expect(
      screen.getByRole("img", { name: "Sky needs your approval" }),
    ).toBeInTheDocument();
  });

  it("shows the sorry pose when a reply fails", async () => {
    api = installFakeApi({ replyError: "the model is down" });
    const user = userEvent.setup();
    renderChat();

    await user.type(screen.getByLabelText("Message"), "hello");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(await screen.findByText("the model is down")).toBeInTheDocument();
    expect(screen.getByRole("img", { name: "Sky shows an error" })).toBeInTheDocument();
    expect(screen.getByText("Sorry")).toBeInTheDocument();
    expect(screen.getByText("Failed")).toBeInTheDocument();
  });

  it("offers the models that can answer and reports a switch", async () => {
    api = installFakeApi();
    const user = userEvent.setup();
    const { onModelChanged } = renderChat();

    const select = await screen.findByLabelText("Model");
    await waitFor(() => expect(select).not.toBeDisabled());
    await user.selectOptions(select, "cloud:gpt-4o-mini");

    await waitFor(() => expect(api?.settingsPuts).toEqual([
      { provider: "cloud", model: "gpt-4o-mini" },
    ]));
    expect(onModelChanged).toHaveBeenCalled();
  });
});
