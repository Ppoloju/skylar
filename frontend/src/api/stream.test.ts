import { describe, expect, it } from "vitest";

import { takeEvents } from "./stream";

describe("takeEvents", () => {
  it("keeps an unfinished event for the next chunk", () => {
    const first = takeEvents('data: {"run_id": "r1"}\n\ndata: {"delta": "He');
    expect(first.events).toEqual([{ run_id: "r1" }]);
    expect(first.rest).toBe('data: {"delta": "He');

    const second = takeEvents(`${first.rest}llo"}\n\n`);
    expect(second.events).toEqual([{ delta: "Hello" }]);
    expect(second.rest).toBe("");
  });

  it("ignores malformed events instead of losing the stream", () => {
    const { events } = takeEvents('data: {oops}\n\ndata: {"done": true}\n\n');
    expect(events).toEqual([{ done: true }]);
  });
});
