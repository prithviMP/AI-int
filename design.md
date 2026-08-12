# AI Interviewer --- Design System & Wireframes

Source of truth for visual design. Product scope comes from `plan.md`; routes and components from `technical-design.md`. Component catalog referenced from [Aceternity UI](https://ui.aceternity.com/components).

------------------------------------------------------------------------

## 1. Design Vision

**Product:** A focused MCQ technical interviewer — configure, answer one question at a time, get a clear assessment.

**Look:** Swiss / flat minimalism. Calm exam-room energy, not “AI SaaS landing page.”

**Signature:** A thin ink progress rail + monospace question counter. Hierarchy comes from type and space, not glow, glass, or gradients.

### Explicitly avoid

- Purple / indigo palettes and purple→pink gradients
- Aurora, sparkles, beams, meteors, lamp, vortex, wavy backgrounds
- Soft cream + terracotta “AI default” looks
- Heavy glassmorphism, neon glow, multi-layer shadows
- Dashboard chrome, stat strips, and decorative card stacks on setup

------------------------------------------------------------------------

## 2. Brand

| Token | Value |
| ----- | ----- |
| Product name | **AI Interviewer** |
| Voice | Direct, calm, precise. No hype. |
| Tagline (optional) | Technical interviews, one question at a time. |
| Logo treatment | Wordmark only for MVP — `AI Interviewer` in display weight. No icon required. |

On `/`, the product name is the primary brand signal in the first viewport (not a tiny nav label).

------------------------------------------------------------------------

## 3. Color System

Cool off-white canvas. Near-black ink. One deep teal-cyan accent for primary actions and selection. No gradient fills.

### Core tokens

| Token | Hex | Role |
| ----- | --- | ---- |
| `--bg` | `#F7F8FA` | Page background |
| `--surface` | `#FFFFFF` | Panels, option rows |
| `--ink` | `#0B1220` | Primary text, strong borders |
| `--muted` | `#5B6574` | Secondary text, hints |
| `--border` | `#E2E6EC` | Dividers, default control borders |
| `--accent` | `#0E7490` | Primary CTA, selected state, progress fill |
| `--accent-hover` | `#155E75` | Hover / pressed primary |
| `--accent-soft` | `#ECFEFF` | Selected option background |
| `--success` | `#047857` | Correct / strong score cue |
| `--warning` | `#B45309` | Caution (unused in MVP UI copy; reserved) |
| `--danger` | `#B91C1C` | Errors, destructive emphasis |
| `--focus` | `#0E7490` | Focus ring (2px offset) |

### Semantic mapping

| Use | Token |
| --- | ----- |
| Page | `--bg` |
| Setup form panel / question panel | `--surface` + `--border` |
| Body text | `--ink` |
| Labels / meta | `--muted` |
| Primary button | `--accent` fill, white text |
| Secondary button | `--surface` fill, `--ink` text, `--border` |
| Selected MCQ option | `--accent-soft` + `--accent` border |
| Hover option (unselected) | `--bg` fill |
| Disabled | 40% opacity; no pointer |
| Error banner | `--danger` text; light red tint `#FEF2F2` bg |

### Contrast rules

- Body text on `--bg` / `--surface`: ≥ 4.5:1
- Primary button white on `--accent`: ≥ 4.5:1
- Never rely on color alone for correct/incorrect — use text labels on the result page

------------------------------------------------------------------------

## 4. Typography

Technical product pairing: geometric display for brand, neutral UI sans for reading, mono for scores and counters.

| Role | Family | Weight | Notes |
| ---- | ------ | ------ | ----- |
| Display / brand | **Outfit** | 600–700 | Product name, page titles |
| UI / body | **IBM Plex Sans** | 400–600 | Questions, labels, feedback |
| Data / mono | **IBM Plex Mono** | 500–600 | `Q 1 / 5`, scores, percentages |

### Scale (desktop)

| Token | Size / line | Use |
| ----- | ----------- | --- |
| `--text-display` | 40px / 1.1 | Brand on setup |
| `--text-h1` | 28px / 1.2 | Page titles (`Interview result`) |
| `--text-h2` | 20px / 1.3 | Section heads (`Strengths`) |
| `--text-body` | 16px / 1.55 | Question stem, paragraphs |
| `--text-ui` | 14px / 1.4 | Labels, buttons, options |
| `--text-meta` | 13px / 1.4 | Hints, errors |
| `--text-mono` | 13–18px / 1.3 | Counters, score figures |

### Type rules

- Sentence case for UI (`Start interview`, not `START INTERVIEW`)
- Letter-spacing on brand: `-0.02em`
- Question stem: max ~65–75 characters per line; wrap naturally
- No decorative gradient text

### Google Fonts import

```css
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=IBM+Plex+Sans:wght@400;500;600&family=Outfit:wght@600;700&display=swap');
```

------------------------------------------------------------------------

## 5. Layout, Spacing, Shape

### Layout

- Max content width: **640px** for setup, interview, result (single-column focus)
- Page padding: **24px** mobile, **40px** desktop
- Vertical rhythm: sections stacked with **32–48px** gaps
- Center the column horizontally; no sidebar for MVP

### Spacing scale

`4 · 8 · 12 · 16 · 24 · 32 · 48 · 64`

### Radius & borders

| Token | Value | Use |
| ----- | ----- | --- |
| `--radius-sm` | `6px` | Inputs, small chips |
| `--radius-md` | `10px` | Option rows, panels |
| `--radius-lg` | `14px` | Main setup / result shell |
| Borders | `1px solid var(--border)` | Default |
| Selected | `1.5px solid var(--accent)` | Options / active chips |

### Elevation

Prefer borders over shadows. If needed for the main panel only:

```text
box-shadow: 0 1px 2px rgba(11, 18, 32, 0.04);
```

No multi-layer “floating card” stacks.

### Progress rail

- Height: `3px`
- Track: `--border`
- Fill: `--accent`
- Full width of content column
- Sits under the question header

------------------------------------------------------------------------

## 6. Motion

Motion is functional only. Prefer 150–250ms ease.

| Moment | Behavior |
| ------ | -------- |
| Page enter | Soft fade-up of main panel (120–180ms) |
| Option select | Border/background instant or ≤150ms |
| Submit → loading | Stateful button: label → spinner |
| Question change | Crossfade question block (200ms) |
| Progress fill | Width transition 200ms |
| Result score | Optional short count-up (≤600ms); respect `prefers-reduced-motion` |

### Reduced motion

If `prefers-reduced-motion: reduce`: no fade-up, no count-up, instant state swaps.

------------------------------------------------------------------------

## 7. Aceternity UI — What to Use

Catalog: https://ui.aceternity.com/components

Use Aceternity for structure and micro-interaction primitives. Restyle to this palette; strip decorative effects.

### Adopt (MVP)

| Need | Aceternity component | How we use it |
| ---- | -------------------- | ------------- |
| Subtle page texture | **Grid and Dot Backgrounds** | Very low-contrast dots/grid behind setup only; opacity ≤ 6% |
| Primary CTA | **Stateful Button** | Start / Submit / Try again — loading + success states |
| Long-wait generate | **Multi Step Loader** or **Loaders** | “Generating questions…” overlay while `POST /start` runs |
| Topic / difficulty / count | **Animated Tabs** (restyled) *or* plain chip group | Segmented controls, not dropdowns if space allows |
| Option focus | **Focus Cards** pattern (restrained) | Soften non-selected options slightly on hover — no blur overload |
| Errors | **Animated Modal** (minimal) | Blocking API failures |
| Empty / recovery | **Empty States** | Session lost / interview not found |
| Result emphasis | **Text Generate Effect** (optional, light) | Recommendation paragraph only — no rainbow colors |
| Result metrics | **Stats Sections** pattern (layout only) | Score / % / correct count in a quiet 3-up row |

### Optional polish (if time)

| Component | Use |
| --------- | --- |
| **Moving Border** | Only on primary CTA, monochrome/teal border — no rainbow |
| **Tailwind CSS buttons** | Base button variants |
| **Hover Border Gradient** | Skip unless forced monochrome |

### Do not use for this product

Aurora Background, Sparkles, Background Beams / Beams With Collision, Background Gradient Animation, Vortex, Wavy Background, Meteors, Glowing Stars, Shooting Stars, Lamp, Google Gemini Effect, Spotlight / Spotlight New, Glowing Effect, Cover (space beams), Colourful Text, Encrypted Text (gimmick), 3D Marquee, Hero Parallax, Wobble Card.

------------------------------------------------------------------------

## 8. Component Inventory (App)

Aligned with `technical-design.md`:

```text
components/
├── interview/
│   ├── InterviewSetup.tsx
│   ├── QuestionCard.tsx
│   ├── AnswerOptions.tsx
│   ├── InterviewProgress.tsx
│   └── InterviewResult.tsx
└── ui/
    ├── Button.tsx          ← Stateful Button pattern
    ├── Select.tsx          ← or ChipGroup / Tabs
    ├── Loading.tsx         ← Multi-step / spinner
    └── ErrorBanner.tsx     ← or Modal
```

### Control patterns

**Chip / segmented control (preferred over native select)**

```text
┌─────────┬─────────┬─────────┐
│  Easy   │ Medium* │  Hard   │   * = filled accent or ink
└─────────┴─────────┴─────────┘
```

**MCQ option row**

```text
┌────────────────────────────────────────────────┐
│  A   O(n)                                      │  unselected: border
└────────────────────────────────────────────────┘
┌────────────────────────────────────────────────┐
│  B   O(log n)                                  │  selected: accent border + soft fill
└────────────────────────────────────────────────┘
```

Labels `A B C D` in mono, muted; option text in body sans.

------------------------------------------------------------------------

## 9. Page Map

| Route | Screen | Goal |
| ----- | ------ | ---- |
| `/` | Setup | Configure topic, difficulty, count → start |
| `/interview` | Interview | Answer one MCQ at a time |
| `/result` | Result | Score, strengths, gaps, recommendation → restart |

Transient UI: starting loader, submitting state, error modal / banner.

------------------------------------------------------------------------

## 10. Wireframes — Desktop (~1280px)

Legend: `█` solid accent · `░` soft fill · `─│┌┐` structure · `*` selected

------------------------------------------------------------------------

### 10.1 Setup — `/`

First viewport = brand + one setup job + one CTA. No feature grid, no stats.

```text
┌──────────────────────────────────────────────────────────────────────────┐
│  bg #F7F8FA + faint grid/dots                                            │
│                                                                          │
│                                                                          │
│                    ┌────────────────────────────────┐                    │
│                    │  AI Interviewer                │  ← Outfit 40px     │
│                    │  Technical interviews, one     │  ← muted tagline   │
│                    │  question at a time.           │                    │
│                    │                                │                    │
│                    │  Topic                         │                    │
│                    │  ┌─────┬──────┬─────┬────┬────┐│                    │
│                    │  │DSA *│ Java │ SQL │LLD │HLD ││  chips             │
│                    │  └─────┴──────┴─────┴────┴────┘│                    │
│                    │                                │                    │
│                    │  Difficulty                    │                    │
│                    │  ┌──────┬────────┬──────┐      │                    │
│                    │  │ Easy │ Medium*│ Hard │      │                    │
│                    │  └──────┴────────┴──────┘      │                    │
│                    │                                │                    │
│                    │  Questions                     │                    │
│                    │  ┌─────┬──────┐                │                    │
│                    │  │ 5 * │  10  │                │                    │
│                    │  └─────┴──────┘                │                    │
│                    │                                │                    │
│                    │  ┌────────────────────────────┐│                    │
│                    │  │      Start interview       ││  accent CTA        │
│                    │  └────────────────────────────┘│                    │
│                    └────────────────────────────────┘                    │
│                                                                          │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘
```

**Starting state (after click)**

```text
┌────────────────────────────────┐
│  AI Interviewer                │
│                                │
│         ◌  spinner             │
│                                │
│  Generating questions…         │
│  DSA · Medium · 5              │  ← mono meta
│                                │
│  [ Multi Step Loader optional ]│
│   ● Preparing                  │
│   ○ Writing questions          │
│   ○ Ready                      │
└────────────────────────────────┘
```

------------------------------------------------------------------------

### 10.2 Interview — `/interview`

```text
┌──────────────────────────────────────────────────────────────────────────┐
│                                                                          │
│                    ┌────────────────────────────────┐                    │
│                    │  Q 1 / 5          DSA · Medium │  mono + muted      │
│                    │  ████████░░░░░░░░░░░░░░░░░░░░░ │  3px progress      │
│                    │                                │                    │
│                    │  What is the time complexity   │                    │
│                    │  of binary search on a sorted  │                    │
│                    │  array?                        │  body 16–18px      │
│                    │                                │                    │
│                    │  ┌────────────────────────────┐│                    │
│                    │  │ A   O(n)                   ││                    │
│                    │  └────────────────────────────┘│                    │
│                    │  ┌────────────────────────────┐│                    │
│                    │  │ B   O(log n)             * ││  selected          │
│                    │  └────────────────────────────┘│                    │
│                    │  ┌────────────────────────────┐│                    │
│                    │  │ C   O(n log n)             ││                    │
│                    │  └────────────────────────────┘│                    │
│                    │  ┌────────────────────────────┐│                    │
│                    │  │ D   O(1)                   ││                    │
│                    │  └────────────────────────────┘│                    │
│                    │                                │                    │
│                    │  ┌────────────────────────────┐│                    │
│                    │  │         Submit answer      ││  disabled until    │
│                    │  └────────────────────────────┘│  selection         │
│                    └────────────────────────────────┘                    │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘
```

**Submitting**

```text
│  ┌────────────────────────────┐│
│  │      ◌ Evaluating…        ││  stateful button
│  └────────────────────────────┘│
│  Options locked (non-interactive)
```

**No per-question score reveal in MVP** (keeps flow moving; feedback lives on result). If later you show instant feedback, use a slim inline note under options — not a modal.

------------------------------------------------------------------------

### 10.3 Result — `/result`

```text
┌──────────────────────────────────────────────────────────────────────────┐
│                                                                          │
│                    ┌────────────────────────────────┐                    │
│                    │  Interview result              │  h1                │
│                    │  DSA · Medium · 5 questions    │  muted meta        │
│                    │                                │                    │
│                    │  ┌─────────┬─────────┬────────┐│                    │
│                    │  │  4 / 5  │   80%   │ 4 right││  mono figures      │
│                    │  │  Score  │ Percent │ Correct││  quiet 3-up        │
│                    │  └─────────┴─────────┴────────┘│                    │
│                    │                                │                    │
│                    │  Strengths                     │  h2                │
│                    │  · Strong algorithm intuition  │                    │
│                    │  · Solid complexity analysis   │                    │
│                    │                                │                    │
│                    │  Areas to improve              │                    │
│                    │  · Tree and graph patterns     │                    │
│                    │                                │                    │
│                    │  Recommendation                │                    │
│                    │  Practice medium-level tree    │                    │
│                    │  and graph problems; review    │                    │
│                    │  recursion depth tradeoffs.    │                    │
│                    │                                │                    │
│                    │  ┌────────────────────────────┐│                    │
│                    │  │     Start another interview││  → navigates `/`   │
│                    │  └────────────────────────────┘│                    │
│                    └────────────────────────────────┘                    │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘
```

Score color cue (secondary to numbers):

- ≥ 80% → `--success` on percentage only  
- 50–79% → `--ink`  
- < 50% → `--warning` on percentage only  

------------------------------------------------------------------------

### 10.4 Error — blocking

```text
┌──────────────────────────────────────┐
│  Couldn’t start interview            │
│                                      │
│  The server didn’t respond in time.  │
│  Check your connection and try again.│
│                                      │
│  [ Dismiss ]        [ Try again ]    │
└──────────────────────────────────────┘
```

Inline field errors (validation): one line under the control in `--danger`, no toast spam.

------------------------------------------------------------------------

### 10.5 Session lost / not found

```text
┌────────────────────────────────┐
│                                │
│     Interview not found        │
│                                │
│  This session may have expired │
│  or the server restarted.      │
│                                │
│  [ Back to setup ]             │
│                                │
└────────────────────────────────┘
```

------------------------------------------------------------------------

## 11. Wireframes — Mobile (~390px)

Same column; chips may wrap; CTA full-width sticky optional at bottom on interview only.

### Setup (mobile)

```text
┌──────────────────────────┐
│                          │
│  AI Interviewer          │
│  One question at a time. │
│                          │
│  Topic                   │
│  [DSA*] [Java] [SQL]     │
│  [LLD] [HLD]             │
│                          │
│  Difficulty              │
│  [Easy] [Medium*] [Hard] │
│                          │
│  Questions               │
│  [5*] [10]               │
│                          │
│  [  Start interview    ] │
│                          │
└──────────────────────────┘
```

### Interview (mobile)

```text
┌──────────────────────────┐
│ Q 2 / 5     DSA · Medium │
│ ██████░░░░░░░░░░░░░░░░░░ │
│                          │
│ Question text wraps      │
│ fully here…              │
│                          │
│ ┌──────────────────────┐ │
│ │ A  Option text…      │ │
│ └──────────────────────┘ │
│ ┌──────────────────────┐ │
│ │ B  Option…         * │ │
│ └──────────────────────┘ │
│ …                        │
│                          │
│ ┌──────────────────────┐ │
│ │    Submit answer     │ │  ← full width
│ └──────────────────────┘ │
└──────────────────────────┘
```

Touch targets ≥ 44px height for options and buttons.

------------------------------------------------------------------------

## 12. Interaction Specs

| Action | Behavior |
| ------ | -------- |
| Select topic / difficulty / count | Single select; previous deselects |
| Start interview | Validate → loading → route `/interview` with first question |
| Select option | Highlight; enable Submit |
| Submit | Lock UI → API → next question or `/result` |
| Browser back during interview | Allow; if state lost, show empty state → setup |
| Start another | Clear client state → `/` |

Keyboard:

- Tab through chips and options
- Space / Enter to select option
- Enter on Submit when enabled
- Visible focus ring: `2px solid var(--focus)` + `2px` offset

------------------------------------------------------------------------

## 13. Copy Guidelines

- Buttons: verb + noun — `Start interview`, `Submit answer`, `Try again`
- Loading: `Generating questions…`, `Evaluating…`
- Errors: what happened + what to do; no apology essays
- Result sections: `Strengths`, `Areas to improve`, `Recommendation`
- Avoid: “Unlock your potential”, “AI-powered magic”, emoji

------------------------------------------------------------------------

## 14. Accessibility Checklist

- [ ] Contrast AA for text and controls  
- [ ] Labels associated with every control group (`Topic`, `Difficulty`, …)  
- [ ] Progress has accessible name: `Question 3 of 5`  
- [ ] Option groups use radiogroup semantics  
- [ ] Modals trap focus and restore on close  
- [ ] `prefers-reduced-motion` honored  
- [ ] No information by color alone on result  

------------------------------------------------------------------------

## 15. Implementation Notes (Next.js + Tailwind)

Suggested CSS variables in `:root` matching §3–§5.

```text
font-display → Outfit
font-sans    → IBM Plex Sans
font-mono    → IBM Plex Mono
```

Aceternity pieces should be copied in and then:

1. Replace purple/indigo classes with `--accent` / neutrals  
2. Remove gradient utilities on backgrounds  
3. Keep Motion only where §6 allows  

MVP polish order:

1. Setup layout + chips + stateful Start  
2. Interview progress + options + Submit  
3. Result 3-up + lists + restart  
4. Loaders + error modal  
5. Optional: faint grid background, text generate on recommendation  

------------------------------------------------------------------------

## 16. Design Acceptance Criteria

Done when:

- Three routes match wireframes in structure and hierarchy  
- Palette has **no** purple/indigo primary and **no** decorative gradients  
- Brand name is dominant on setup  
- Interview feels like a single focused task (one column, one question)  
- Result is scannable in under 10 seconds (score → strengths → gaps → next action)  
- Motion is quiet; reduced-motion works  

------------------------------------------------------------------------

## 17. Reference

| Doc | Role |
| --- | ---- |
| `plan.md` | Screens, flow, MVP scope |
| `technical-design.md` | Routes, components, API states |
| [Aceternity Components](https://ui.aceternity.com/components) | Primitives to adapt |

**Direction summary:** cool paper, ink type, teal action, mono counters, one column, almost no ornament — a modern exam desk, not an AI marketing site.
