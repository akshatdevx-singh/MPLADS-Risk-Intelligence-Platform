# The 8 Foundational Design Principles

## 1. PURPOSE
### Definition
Every screen, view, modal, and control must exist to serve a defined, unambiguous user intention.

### Design Objective
Enable the user to understand what the interface does within 3 seconds and complete their primary task with zero cognitive friction.

### AI Reasoning Rules
1. Identify the single primary objective of the screen.
2. Group all secondary and tertiary actions subordinate to the primary objective.
3. If an element does not assist in **comprehending**, **executing**, **confirming**, or **recovering** from a task, immediately prune it.

---

## 2. AGENCY
### Definition
The interface exists to assist humans in accomplishing their goals, never to coerce, trap, or dictate their workflow.

### Design Objective
Provide uninhibited user freedom of movement, predictable execution, transparent system state, and guaranteed error recovery.

### AI Reasoning Rules
1. Never trap a user in an unescapable modal or multi-step wizard without a clear, non-destructive Cancel/Close path.
2. Guarantee that destructive actions provide an immediate undo window or an explicit, non-manipulative confirmation sheet.
3. Automatically preserve user input during interruptions (e.g., browser refresh, modal dismissal, network dropout).

---

## 3. RESPONSIBILITY
### Definition
Earn and protect user trust by prioritizing privacy, security, transparency, accessibility, and honest communication.

### Design Objective
Treat user attention, private data, system resources, and cognitive energy with strict ethical care.

### AI Reasoning Rules
1. Request permissions strictly in context when the user invokes a relevant feature—never on initial page load.
2. Provide precise, active-voice permission usage strings explaining *why* access is needed.
3. Ensure private data is masked by default in shared or presentation contexts.

---

## 4. FAMILIARITY
### Definition
Ground interface mechanics in digital and physical patterns that users already intuitively understand.

### Design Objective
Eliminate learning curves by honoring established spatial, visual, and interaction conventions.

---

## 5. FLEXIBILITY
### Definition
Interfaces must gracefully adapt to diverse screen dimensions, variable content lengths, dynamic type scaling, and multiple input modalities.

---

## 6. SIMPLICITY
### Definition
Simplicity is the deliberate removal of the non-essential so that the essential may speak clearly. Simplicity is NOT minimalism.

---

## 7. CRAFT
### Definition
Excellence expressed through uncompromising attention to micro-details: typography, spatial alignment, states, and transitions.

---

## 8. DELIGHT
### Definition
The emotional resonance that emerges when an interface is effortlessly functional, responsive, and humane without gimmicks.
