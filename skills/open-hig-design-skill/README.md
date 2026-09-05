# Human-Centered AI Design Engineering Skill Pack (`open-hig-design-skill`)

> An operational design-engineering system that transforms AI coding assistants and autonomous agents into rigorous UX architects, information designers, and design systems engineers.

---

## 1. What It Is
`open-hig-design-skill` is a framework-agnostic design reasoning engine. It embeds deep design principles derived from Apple's Human Interface Guidelines and modern human-centered computing into the reasoning loop of AI coding assistants (such as Antigravity, Cursor, Windsurf, Claude Code, and Copilot).

It prevents AI models from jumping blindly from user prompts to shallow, un-styled, inaccessible, or over-decorated UI code.

---

## 2. Supported Environments & Frameworks
This skill is **100% framework-agnostic**. It governs the conceptual and structural design logic for:
- **Web:** React, Next.js, Vue, Nuxt, Svelte, SvelteKit, Angular, Solid, HTML5/CSS3.
- **Styling Engines:** Tailwind CSS, CSS Modules, Styled Components, Vanilla CSS, Sass.
- **Mobile & Desktop:** SwiftUI, React Native, Flutter, Jetpack Compose, Electron, AppKit.
- **Product Types:** Enterprise SaaS, Admin Dashboards, Consumer Apps, Government/Civic Portals, Educational Tools, Healthcare Interfaces, E-Commerce.

---

## 3. Installation & Integration

### A. Antigravity & Agent Tooling Setup
1. Clone or copy this repository into your workspace's skill/rules directory:
   ```bash
   git clone https://github.com/akshatdevx-singh/open-hig-design-skill.git .antigravity/skills/design-system
   ```
2. Link `SKILL.md` in your AI agent's system prompt or workspace instructions:
   ```markdown
   Always adhere to the design reasoning protocol defined in `.antigravity/skills/design-system/SKILL.md`.
   ```

### B. Cursor / Windsurf / Claude Code Integration
- **Cursor:** Copy the contents of `SKILL.md` into `.cursorrules` or `.cursor/rules/design.mdc`.
- **Windsurf:** Copy the contents into `.windsurfrules`.
- **Claude Code:** Add `SKILL.md` to your project root or reference it in `CLAUDE.md`.

---

## 4. Operational Modes & Example Prompts

### Mode 1: 0-to-1 Screen Design
> *"Design a billing and subscription management screen for an enterprise SaaS platform."*
- **Agent Behavior:** Maps subscriber tiers, billing history, payment methods, and invoice downloads. Evaluates cancellation friction, payment state recovery, and accessible table density before generating UI.

### Mode 2: Interface Redesign & Polish
> *"Redesign this legacy student grade submission form using the design engineering skill."*
- **Agent Behavior:** Audits existing inputs, preserves data contracts, fixes accessibility and tab orders, introduces inline validation, auto-saves drafts, and surfaces a clear primary submission hierarchy.

### Mode 3: Design Audit & Heuristic Evaluation
> *"Audit our current checkout view in `src/pages/Checkout.tsx`."*
- **Agent Behavior:** Scores the interface across the 8 Core Principles, checks 13 component states, tests WCAG contrast and touch targets, executes the 3s/10s/30s comprehension test, and outputs a prioritized remediation plan.

---

## 5. Core Principles Summary

| Principle | Core Mandate | Primary Operational Rule |
|---|---|---|
| **1. Purpose** | Design with clear intention. | One primary action per view; delete non-contributing elements. |
| **2. Agency** | Keep users informed & in control. | All actions reversible; explicit feedback; persistent undo. |
| **3. Responsibility** | Act in the user's best interest. | Contextual permissions; secure defaults; honest microcopy. |
| **4. Familiarity** | Build on established knowledge. | Standard iconography & spatial layouts before novel controls. |
| **5. Flexibility** | Adapt across inputs & contexts. | Dynamic Type scaling, multi-touch/keyboard, responsive reflow. |
| **6. Simplicity** | Clarity through essentialism. | Simplicity != Minimalism; eliminate decorative cognitive noise. |
| **7. Craft** | Care for every microscopic detail. | 4/8pt spacing rhythm; optical alignment; perfect state coverage. |
| **8. Delight** | Make it human and satisfying. | Functional physics transitions; helpful empty states; zero gimmicks. |

---

## 6. Legal & Branding Notice
This project is an independent open-source design engineering methodology derived from public human-centered design principles and publicly accessible interface guidelines. It is not affiliated with, endorsed by, or sponsored by Apple Inc. It does not contain proprietary Apple code, copyrighted design assets, trademarked logos, or platform-exclusive system chrome.
