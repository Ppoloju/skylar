import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import type { KnowledgeDocument } from "../api/types";
import { installFakeApi } from "../test/fakeApi";
import type { FakeApi } from "../test/fakeApi";
import { KnowledgeView } from "./KnowledgeView";

let api: FakeApi | null = null;

afterEach(() => {
  api?.restore();
  api = null;
});

function document(overrides: Partial<KnowledgeDocument> = {}): KnowledgeDocument {
  return {
    id: "d1",
    name: "orion.pdf",
    kind: "pdf",
    size: 2048,
    pages: 3,
    chunks: 7,
    created_at: "2026-11-25T10:00:00+00:00",
    ...overrides,
  };
}

describe("KnowledgeView", () => {
  it("lists the uploaded documents", async () => {
    api = installFakeApi({ documents: [document()] });
    render(<KnowledgeView />);

    expect(await screen.findByText("orion.pdf")).toBeInTheDocument();
    expect(screen.getByText("3")).toBeInTheDocument();
    expect(screen.getByText("2 kB")).toBeInTheDocument();
  });

  it("uploads a file and shows it", async () => {
    api = installFakeApi();
    const user = userEvent.setup();
    render(<KnowledgeView />);

    await user.upload(
      screen.getByLabelText("Upload a document"),
      new File(["pdf bytes"], "plan.pdf", { type: "application/pdf" }),
    );

    expect(await screen.findByText("plan.pdf")).toBeInTheDocument();
  });

  it("deletes a document", async () => {
    api = installFakeApi({ documents: [document()] });
    const user = userEvent.setup();
    render(<KnowledgeView />);

    await screen.findByText("orion.pdf");
    await user.click(screen.getByRole("button", { name: "Delete" }));

    await waitFor(() => expect(screen.queryByText("orion.pdf")).not.toBeInTheDocument());
  });
});
