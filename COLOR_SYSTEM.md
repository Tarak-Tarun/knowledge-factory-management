# 🎨 Complete Color System - Knowledge Factory

Comprehensive guide for all role-based colors across the platform.

---

## 🌊 Master Color Palette

### Admin Role (CoastalSeven Brand)
```
Primary:    #16BAAD - Teal
Secondary:  #063342 - Navy
Tailwind:   from-brand-600 via-brand-700 to-brand-900
Uses:       Hero sections, KPI cards, buttons, accents
```

### Technical Lead Role (Emerald Green)
```
Primary:    #16a34a - Emerald 600
Secondary:  #166534 - Emerald 700
Tailwind:   from-emerald-600 via-emerald-700 to-emerald-900
Uses:       Hero sections, cards, progress bars, accents
```

### Intern Role (Purple)
```
Primary:    #a855f7 - Purple 600
Secondary:  #7e22ce - Purple 700
Tailwind:   from-purple-600 via-purple-700 to-purple-900
Uses:       Hero sections, KPI cards, buttons, accents
```

---

## 📊 Color Usage by Component

### Hero Sections

#### Admin Page
```jsx
<div className="bg-gradient-to-br from-brand-600 via-brand-700 to-brand-900 text-white">
  <h1>Admin Page Title</h1>
</div>
```
**Colors**: Teal → Navy gradient

#### TL Page
```jsx
<div className="bg-gradient-to-br from-emerald-600 via-emerald-700 to-emerald-900 text-white">
  <h1>TL Page Title</h1>
</div>
```
**Colors**: Emerald gradient

#### Intern Page
```jsx
<div className="bg-gradient-to-br from-purple-600 via-purple-700 to-purple-900 text-white">
  <h1>Intern Page Title</h1>
</div>
```
**Colors**: Purple gradient

---

### KPI Cards

#### Admin KPI
```jsx
<KpiCard accent="from-blue-500 to-blue-700" />    // Blue
<KpiCard accent="from-brand-500 to-brand-700" />  // Teal
<KpiCard accent="from-emerald-500 to-emerald-700" /> // Green
```

#### TL KPI
```jsx
<KpiCard accent="from-emerald-500 to-emerald-700" /> // Emerald
<KpiCard accent="from-emerald-600 to-emerald-800" /> // Darker Emerald
<KpiCard accent="from-amber-500 to-amber-700" />     // Amber (contrast)
```

#### Intern KPI
```jsx
<KpiCard accent="from-purple-500 to-purple-700" />   // Purple
<KpiCard accent="from-purple-400 to-purple-600" />   // Lighter Purple
<KpiCard accent="from-purple-600 to-purple-800" />   // Darker Purple
```

---

### Buttons by Role

#### Admin Button
```jsx
<button className="bg-brand-600 hover:bg-brand-700 text-white">
  Admin Action
</button>
```
**Color**: Teal

#### TL Button
```jsx
<button className="bg-emerald-600 hover:bg-emerald-700 text-white">
  TL Action
</button>
```
**Color**: Emerald

#### Intern Button
```jsx
<button className="bg-purple-600 hover:bg-purple-700 text-white">
  Intern Action
</button>
```
**Color**: Purple

---

### Links & Text

#### Admin Links
```jsx
<a className="text-brand-600 hover:text-brand-700">Admin Link</a>
<span className="text-brand-600 bg-brand-100">Badge</span>
```

#### TL Links
```jsx
<a className="text-emerald-600 hover:text-emerald-700">TL Link</a>
<span className="text-emerald-600 bg-emerald-100">Badge</span>
```

#### Intern Links
```jsx
<a className="text-purple-600 hover:text-purple-700">Intern Link</a>
<span className="text-purple-600 bg-purple-100">Badge</span>
```

---

### Quick Links/Cards

#### Admin Quick Link
```jsx
<div className="bg-gradient-to-br from-brand-400 to-brand-600 opacity-10">
  bg-gradient accent
</div>
```

#### TL Quick Link
```jsx
<div className="bg-gradient-to-br from-emerald-400 to-emerald-600 opacity-10">
  bg-gradient accent
</div>
```

#### Intern Quick Link
```jsx
<div className="bg-gradient-to-br from-purple-400 to-purple-600 opacity-10">
  bg-gradient accent
</div>
```

---

## 📱 Sidebar Colors by Role

### Admin Sidebar
```jsx
<aside className="bg-gradient-to-b from-brand-800 to-brand-950">
  NavLink active: bg-white/25
  accent: text-brand-300
</aside>
```

### TL Sidebar
```jsx
<aside className="bg-gradient-to-b from-emerald-800 to-emerald-950">
  NavLink active: bg-white/25
  accent: text-emerald-300
</aside>
```

### Intern Sidebar
```jsx
<aside className="bg-gradient-to-b from-purple-800 to-purple-950">
  NavLink active: bg-white/25
  accent: text-purple-300
</aside>
```

---

## 🎯 Color Selection Guide

### When to use each color:

| Element | Admin | TL | Intern |
|---------|-------|----|----|
| Hero Sections | Teal | Emerald | Purple |
| KPI Cards | Teal/Blue | Emerald | Purple |
| Buttons | Teal | Emerald | Purple |
| Links | Teal | Emerald | Purple |
| Accents | brand-100/600 | emerald-100/600 | purple-100/600 |
| Sidebar | from-brand-800 | from-emerald-800 | from-purple-800 |
| Progress Bars | brand-600 | emerald-600 | purple-600 |
| Hover Effects | brand-700 | emerald-700 | purple-700 |

---

## 🔄 Color Conversion Cheatsheet

### Admin (Teal/Brand)
```
Light:    brand-100  (#ccf0ea)
Lighter:  brand-200  (#99e1d5)
Medium:   brand-500  (#16BAAD) - Primary
Dark:     brand-600  (#0fa39f)
Darker:   brand-700  (#0a8f91)
Darkest:  brand-900  (#063342) - Navy
```

### TL (Emerald)
```
Light:    emerald-100  (#dcfce7)
Lighter:  emerald-200  (#bbf7d0)
Medium:   emerald-500  (#10b981)
Dark:     emerald-600  (#059669)
Darker:   emerald-700  (#047857)
Darkest:  emerald-900  (#064e3b)
```

### Intern (Purple)
```
Light:    purple-100  (#f3e8ff)
Lighter:  purple-200  (#e9d5ff)
Medium:   purple-500  (#a855f7)
Dark:     purple-600  (#9333ea)
Darker:   purple-700  (#7e22ce)
Darkest:  purple-900  (#581c87)
```

---

## ✅ Current Implementation Status

### Admin Pages ✅
- [x] AdminDashboard - Teal hero + cards
- [x] BatchManagement - Teal hero + table
- [x] BatchDetails - Teal theme
- [x] DistrictAdmin - Teal theme
- [x] DistrictMapping - Teal theme
- [x] All admin pages - Consistent teal

### TL Pages ✅
- [x] TLDashboard - Emerald hero + cards + batch cards
- [x] Emerald KPI cards
- [x] Emerald progress bars
- [x] All TL pages - Consistent emerald

### Intern Pages ✅
- [x] InternDashboard - Purple hero
- [x] Purple KPI cards
- [x] Purple buttons
- [x] Purple check-in widget
- [x] Purple quick links
- [x] All intern pages - Consistent purple

### Sidebar ✅
- [x] Admin sidebar - brand colors (teal)
- [x] TL sidebar - emerald colors
- [x] Intern sidebar - purple colors
- [x] Role badges - appropriate colors

---

## 🎨 Visual Examples

### Admin Dashboard Hero
```
███████████████████████████████████████
█ Teal to Navy Gradient                  █
█ White text                             █
█ Hero content                           █
███████████████████████████████████████
```

### TL Dashboard Hero
```
███████████████████████████████████████
█ Emerald Gradient                       █
█ White text                             █
█ Team Performance Hub                   █
███████████████████████████████████████
```

### Intern Dashboard Hero
```
███████████████████████████████████████
█ Purple Gradient                        █
█ White text                             █
█ Welcome Back                           █
███████████████████████████████████████
```

---

## 📋 Checklist for New Pages

When creating new pages:

- [ ] Hero section uses role-appropriate gradient
- [ ] KPI cards use role color accents
- [ ] Buttons use role primary color
- [ ] Links use role color
- [ ] Progress bars use role color
- [ ] Badges use role color
- [ ] Hover states consistent
- [ ] Sidebar active state matches role
- [ ] All text has good contrast
- [ ] Mobile looks correct

---

## 🚨 Common Mistakes to Avoid

❌ Don't use brand-600 on TL pages (use emerald)
❌ Don't use emerald on Admin pages (use brand/teal)
❌ Don't use purple on Admin pages (use brand/teal)
❌ Don't mix color schemes on same page
❌ Don't forget hover states for buttons
❌ Don't use wrong gradient directions
❌ Don't forget opacity for decorative circles

✅ Always use role-appropriate colors
✅ Keep gradients consistent (via-700)
✅ Maintain white text on dark backgrounds
✅ Use proper contrast ratios
✅ Apply hover effects consistently

---

## 🔧 Implementation Tips

### Quick Find & Replace
```
# For Admin pages, use:
from-brand-600 via-brand-700 to-brand-900

# For TL pages, use:
from-emerald-600 via-emerald-700 to-emerald-900

# For Intern pages, use:
from-purple-600 via-purple-700 to-purple-900
```

### Color Testing
1. Sidebar color test: Does sidebar match hero?
2. Button test: Do buttons match hero color?
3. Card test: Do accent circles match hero?
4. Link test: Do links use role color?
5. Contrast test: Is text readable on backgrounds?

---

## 📊 Color Consistency Matrix

| Component | Admin (Teal) | TL (Emerald) | Intern (Purple) |
|-----------|---------|------|---------|
| Hero Section | brand-600 | emerald-600 | purple-600 |
| Sidebar | brand-800 | emerald-800 | purple-800 |
| Primary Button | brand-600 | emerald-600 | purple-600 |
| Secondary Button | slate-200 | slate-200 | slate-200 |
| Link Text | brand-600 | emerald-600 | purple-600 |
| Accent Circle | brand-400 | emerald-400 | purple-400 |
| Progress Bar | brand-600 | emerald-600 | purple-600 |
| Badge Bg | brand-100 | emerald-100 | purple-100 |
| Badge Text | brand-800 | emerald-800 | purple-800 |

---

## 🎯 Final Verification

After implementing all colors, verify:

✅ Admin pages have Teal/Navy colors
✅ TL pages have Emerald colors
✅ Intern pages have Purple colors
✅ Sidebars match role colors
✅ Buttons match role colors
✅ Links match role colors
✅ All gradients are correct
✅ All hover states work
✅ Mobile responsive
✅ No mixed color schemes

---

**Version**: 2.0
**Last Updated**: April 2026
**Status**: Complete and Consistent ✅

All pages now follow their role-specific color scheme!
