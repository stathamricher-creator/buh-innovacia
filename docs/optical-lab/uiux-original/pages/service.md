# Service Page Overrides

> **PROJECT:** Buhinnovacia Optical Intelligence
> **Generated:** 2026-12-14 02:59:47
> **Page Type:** Product Detail

> ⚠️ **IMPORTANT:** Rules in this file **override** the Master file (`design-system/MASTER.md`).
> Only deviations from the Master are documented here. For all other rules, refer to the Master.

---

## Page-Specific Rules

### Layout Overrides

- **Max Width:** 1200px (standard)
- **Layout:** Full-width sections, centered content

### Spacing Overrides

- No overrides — use Master spacing

### Typography Overrides

- No overrides — use Master typography

### Color Overrides

- No overrides — use Master colors

### Component Overrides

- Avoid: Leave a corrected error on screen until the next submit or until focus leaves the field

---

## Page-Specific Components

- No unique components for this page

---

## Recommendations

- Effects: WebGL/Three.js 3D, realistic shadows (layers), physics lighting, parallax (3-5 layers), smooth 3D (300-400ms)
- Forms: Once a field shows an error re-check it on input (at the latest on blur) and remove the message, error styling and aria-invalid the moment it passes; re-check dependent fields such as a password confirmation; on resubmit revalidate every field and drop stale error summary items
