# Primary Color Rule

## Main Rule
**The primary color of this project is `#109f86` (teal/cyan green).**

## Guidelines

### 1. Use Primary Color Consistently
- All primary buttons, links, and interactive elements should use `#109f86`
- Use this color for brand elements and call-to-action buttons
- Maintain consistency across Front, Admin, and Back components

### 2. Color Variations
- **Primary**: `#109f86` (main brand color)
- **Primary Hover**: Darker shade of `#109f86` (e.g., `#0d8a73`)
- **Primary Light**: Lighter shade of `#109f86` (e.g., `#14b8a6`)

### 3. Implementation
```css
/* Primary color */
--primary: #109f86;

/* Usage in Tailwind */
bg-[#109f86]
text-[#109f86]
border-[#109f86]

/* Gradient usage */
from-[#109f86] to-[#0d8a73]
```

### 4. Components to Update
- All buttons with primary styling
- Links and interactive elements
- Form elements (focus states)
- Navigation elements
- Brand elements

### 5. Examples

#### ✅ Correct Usage
```css
.button-primary {
  background-color: #109f86;
  color: white;
}

.button-primary:hover {
  background-color: #0d8a73;
}
```

#### ❌ Wrong Usage
```css
.button-primary {
  background-color: #3182ce; /* Wrong - this is blue */
  color: white;
}
```

## Enforcement
- Always use `#109f86` as the primary color
- Never use blue (`#3182ce`) as primary color
- Check existing CSS variables and update if needed
- Ensure consistency across all components

## Related Files
- `Front/src/assets/css/globals.css`
- `Admin/src/assets/styles/palette.css`
- All component files using primary colors

## Summary
**CRITICAL: The primary color is `#109f86` (teal/cyan green), NOT blue. Always use this color for primary elements.**
