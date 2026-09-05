# Agency Engine & 13-State Machine

## 1. The 13 Mandatory Component & View States
1. DEFAULT
2. HOVER
3. FOCUS-VISIBLE
4. ACTIVE / PRESSED
5. DISABLED
6. LOADING / PENDING
7. SUCCESS
8. WARNING
9. ERROR / INVALID
10. EMPTY
11. PARTIAL / FILTERED
12. OFFLINE
13. PERMISSION DENIED

## 2. Reversibility & Error Recovery Architecture
- **Reversible (Low/Medium Risk):** Execute immediately + provide transient "Undo" toast.
- **Irreversible (High/Destructive Risk):** Explicit Confirmation Modal + Destructive Styling (Red button + exact impact explanation).
