# 08. Avatar Design Brief (Figma)

A cute, approachable face for SKYLAR that shows what it is doing: listening, thinking, speaking. The avatar is a friendly **status display**, not a replacement for clear text and indicators.

## Goals

- Feels warm, simple and trustworthy. Not creepy, not realistic.
- Readable at small sizes (a corner of the screen) and large sizes.
- Easy to animate with plain SVG and CSS, so it needs no paid tools.
- Clearly shows state: idle, listening, thinking, speaking, error.

## Concept options (pick one in Phase 6B)

| Option | Idea | Why |
|---|---|---|
| **A. Cloud sprite** (recommended) | A soft rounded cloud or blob with big eyes and a small mouth, floating gently | Fits the name "Sky". Simple shapes are easy to animate |
| B. Round helper bot | A small rounded robot with a sky-blue screen face | Familiar assistant feel. Slightly more parts to animate |
| C. Orb with a face | A glowing orb with two eyes and a smile line | The simplest build. Closest to a JARVIS-style light |

Start with a **head or bust only** (no arms or legs). Add a body later if you want.

Do not copy existing characters. Make your own shapes so you own the result.

## Style rules

| Rule | Detail |
|---|---|
| Look | Flat vector, rounded shapes, no hard corners |
| Colours | 3 main colours plus 2 accents |
| Outline | None, or one soft navy line weight used everywhere |
| Face | Big eyes set low and wide, small simple mouth, optional blush |
| Detail | Few shapes. Every extra shape must be animated or removed |
| Light and dark | Test the avatar on a light and a dark background |

Starting palette (change freely):

| Use | Colour | Hex |
|---|---|---|
| Body | Sky blue | `#8EC5FF` |
| Highlight | Cloud white | `#F7FAFF` |
| Eyes and mouth | Deep navy | `#1F2A44` |
| Blush and spark | Warm yellow | `#FFC857` |
| Success | Mint | `#7EDDB0` |
| Error | Soft coral | `#FF8A80` |

## States and expressions

| State | When it shows | Eyes | Mouth | Motion |
|---|---|---|---|---|
| Idle | Waiting | Open, blink every few seconds | Small smile | Slow float up and down |
| Listening | Microphone active | Wide open | Closed, slight curve | Leans in a little, soft pulse ring |
| Thinking | Model or agent working | Looking up or to the side | Small "hmm" shape | Gentle sway, optional dots |
| Speaking | Voice reply playing | Open, relaxed | Opens with the audio loudness | Small bounce on emphasis |
| Happy | Task done | Curved happy eyes | Wide smile | Quick bounce |
| Curious | Needs more info | One brow raised | Small open mouth | Head tilt |
| Needs approval | An approval is waiting | Looking toward the approval panel | Neutral | Soft attention pulse |
| Sorry / error | Something failed | Soft, slightly down | Small frown | Slow sink |
| Sleeping | Idle for a long time or off | Closed | Neutral | Very slow breathing |

## Mouth shapes (keep it simple)

Use 5 mouth shapes and drive them from the **audio loudness**, not from exact speech sounds:

| Shape | Use |
|---|---|
| Closed | Silence, idle |
| Small open | Quiet speech |
| Wide open | Loud speech |
| Round "oo" | Optional accent |
| Smile | Happy state |

## Figma setup

| Page | Content |
|---|---|
| 01 Concepts | Rough thumbnails of 3 ideas, pick one |
| 02 Style | Palette, shapes, size rules, light and dark tests |
| 03 Character | Base body as components |
| 04 Expressions | Component set `Face` with variant properties for eyes, mouth, brows, cheeks |
| 05 Export | Final frames, one per state, named for export |

Tips:
- Use **components and variants** so changing an eye updates every state.
- Name layers exactly as the code will use them: `avatar/body`, `eyes/open`, `eyes/closed`, `eyes/happy`, `mouth/closed`, `mouth/small`, `mouth/wide`, `mouth/oo`, `mouth/smile`. Layer names become SVG ids.
- Figma's free plan gives unlimited personal drafts and 3 Figma Design files per team. One file with five pages fits. Free version history is 30 days, so **commit your exports to Git**.
- If you need more files, use another draft or the free open-source tool Penpot.
- Figma may also offer education access for students. Check eligibility on Figma's education page.

## Export and clean-up

1. Export each layer group as **SVG** (outline text, keep ids).
2. Run **SVGO** (free) to remove extra code. Figma SVG can be messy, so open the result and check it.
3. Keep the whole avatar under about 100 KB.
4. Save to `apps/web/src/assets/avatar/` and commit.

## How it runs in the app

Recommended for the prototype: **inline SVG, animated with CSS**. No extra libraries and it stays free.

| Option | Cost | Use |
|---|---|---|
| Inline SVG + CSS (recommended) | Free | Blink, float, mouth scale. Fully in your control |
| Lottie | Free player, plugin limits vary | Pre-made animation files. Check plugin terms |
| Rive | Free tier, check limits | State machines. Extra tool to learn |

React component:

```tsx
<SkylarAvatar
  state="idle" | "listening" | "thinking" | "speaking" | "happy"
        | "curious" | "approval" | "error" | "sleeping"
  mouthLevel={0..1}
/>
```

- `state` comes from backend events (voice active, agent running, approval pending, error).
- `mouthLevel` comes from the speech audio through the browser's audio analyser. Louder means a wider mouth.

## Accessibility and comfort

- Respect `prefers-reduced-motion`: show still poses with no float or bounce.
- Never use the avatar as the **only** signal. Show a text status too (for example "Listening").
- The microphone-active indicator stays separate, always visible, and never part of the cute design.
- Keep contrast high enough for the face to read on light and dark themes.
- Do not claim the avatar feels emotions. It shows the system's status in a friendly way.

## Design checklist

- [] One concept chosen and a name written down
- [] Palette and style rules fixed on the Style page
- [] All 9 states drawn and named
- [] 5 mouth shapes drawn
- [] Looks good small (about 64 px) and large (about 400 px)
- [] Works on light and dark backgrounds
- [] Layers named for code, SVG exported and cleaned
- [] Exports committed to Git

## Later (not in the prototype)

- A body, hands and gestures
- A 3D avatar
- Custom skins and colours
- Full lip-sync from speech sounds
