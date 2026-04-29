# 🎨 Design Reference Guide - Knowledge Factory

A quick visual reference for implementing consistent UI components.

---

## 🌈 Color Palette Quick Reference

### Brand Colors (Primary)
```
50   → #eff6ff (Lightest)
100  → #dbeafe
500  → #3b82f6 (Mid - Actions)
600  → #2563eb (Primary CTA)
700  → #1d4ed8 (Hover State)
900  → #1e3a8a (Darkest - Headers)
```

### Role Accent Colors
| Role | Color | Hex | Usage |
|------|-------|-----|-------|
| Admin | Sky Blue | `#0284c7` | Admin interfaces, badges |
| TL | Emerald | `#16a34a` | Leadership dashboards, progress |
| Intern | Purple | `#a855f7` | Intern pages, personal content |

---

## 📐 Component Library

### 1️⃣ Hero Section Template
```jsx
<div className="rounded-2xl bg-gradient-to-br from-[role-color-600] via-[role-color]-700 to-[role-color]-900 text-white p-12 shadow-2xl overflow-hidden relative">
  {/* SVG Pattern at 10% opacity */}
  <div className="absolute inset-0 opacity-10">
    <svg viewBox="0 0 400 200">
      {/* Decorative shapes */}
    </svg>
  </div>

  <div className="relative z-10">
    <div className="inline-block px-3 py-1 bg-white/20 backdrop-blur rounded-full text-xs font-semibold uppercase tracking-wider mb-2">
      📊 Section Title
    </div>
    <h1 className="text-5xl font-bold mt-3 leading-tight">Page Heading</h1>
    <p className="text-base opacity-95 mt-3 max-w-2xl leading-relaxed">
      Description text here...
    </p>
  </div>
</div>
```

**Colors by Role**:
- Admin: `from-brand-600 via-brand-700 to-brand-900`
- TL: `from-emerald-500 via-emerald-600 to-emerald-900`
- Intern: `from-brand-500 via-brand-600 to-brand-900`

---

### 2️⃣ KPI Card Template
```jsx
<div className="relative overflow-hidden rounded-xl bg-gradient-to-br from-white to-slate-50 shadow-md border border-slate-200 p-5 hover:shadow-lg hover:-translate-y-1 transition">
  {/* Decorative circles */}
  <div className="absolute -right-6 -top-6 w-24 h-24 rounded-full bg-gradient-to-br from-[color]-400 to-[color]-600 opacity-10" />
  <div className="absolute -right-10 -bottom-10 w-32 h-32 rounded-full bg-gradient-to-br from-[color]-400 to-[color]-600 opacity-5" />

  <div className="relative z-10">
    <div className="text-3xl mb-2">📊</div>
    <div className="text-xs uppercase tracking-wide text-slate-500 font-bold">Label</div>
    <div className="text-4xl font-bold text-slate-900 mt-2">Value</div>
  </div>
</div>
```

**Layout**: `grid grid-cols-2 md:grid-cols-4 gap-4`

---

### 3️⃣ Form Card Template
```jsx
<form className="card max-w-3xl space-y-5 border-2 border-brand-200 bg-gradient-to-br from-white to-blue-50">
  <div className="pb-3 border-b border-brand-100">
    <h3 className="font-bold text-lg text-slate-900">Form Title</h3>
    <p className="text-sm text-slate-600 mt-1">Description...</p>
  </div>

  <div className="grid grid-cols-2 gap-4">
    <div>
      <label className="block text-sm font-bold text-slate-700 mb-2">Field Label</label>
      <input className="w-full px-4 py-3 border border-slate-200 rounded-lg focus:ring-2 focus:ring-brand-500 focus:border-transparent" />
    </div>
  </div>

  <div className="flex gap-3 pt-3 border-t border-brand-100">
    <button className="flex-1 bg-brand-600 hover:bg-brand-700 text-white font-bold py-3 px-4 rounded-lg transition">
      ✨ Submit
    </button>
    <button className="flex-1 bg-slate-200 hover:bg-slate-300 text-slate-700 font-bold py-3 px-4 rounded-lg transition">
      Cancel
    </button>
  </div>
</form>
```

---

### 4️⃣ Table Header Template
```jsx
<table className="w-full">
  <thead className="bg-gradient-to-r from-brand-50 to-blue-50 border-b-2 border-brand-200">
    <tr>
      <th className="px-6 py-3 text-left text-sm font-bold text-slate-700">Column 1</th>
      <th className="px-6 py-3 text-left text-sm font-bold text-slate-700">Column 2</th>
      <th className="px-6 py-3 text-right text-sm font-bold text-slate-700">Action</th>
    </tr>
  </thead>
  <tbody className="divide-y divide-slate-100">
    <tr className="hover:bg-brand-50 transition">
      <td className="px-6 py-4 font-semibold text-slate-900">Data</td>
    </tr>
  </tbody>
</table>
```

---

### 5️⃣ Status Badge Templates

**Primary Badge**:
```jsx
<span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-brand-100 text-brand-800 text-sm font-medium">
  📍 Status
</span>
```

**District Badge**:
```jsx
<span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-amber-100 text-amber-800 text-sm font-medium">
  📍 Guntur
</span>
```

**Success Badge**:
```jsx
<span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-emerald-100 text-emerald-800 text-sm font-medium">
  ✓ Active
</span>
```

**Warning Badge**:
```jsx
<span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-amber-100 text-amber-800 text-sm font-medium">
  ⚠️ Pending
</span>
```

**Error Badge**:
```jsx
<span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-red-100 text-red-800 text-sm font-medium">
  ✕ Failed
</span>
```

---

### 6️⃣ Progress Bar Template
```jsx
<div className="h-2 bg-slate-200 rounded-full overflow-hidden">
  <div className="h-full bg-gradient-to-r from-[color]-400 to-[color]-600 rounded-full transition-all"
       style={{ width: `${percentage}%` }} />
</div>
```

**Color Variants**:
- Brand: `from-brand-400 to-brand-600`
- Emerald: `from-emerald-400 to-emerald-600`
- Amber: `from-amber-400 to-amber-600`

---

### 7️⃣ Quick Link Card Template
```jsx
<Link to="/path" className="relative overflow-hidden rounded-xl bg-gradient-to-br from-white to-slate-50 shadow-md border border-slate-200 p-6 hover:shadow-xl hover:-translate-y-1 transition group">
  <div className="absolute -right-8 -top-8 w-24 h-24 rounded-full bg-gradient-to-br from-brand-400 to-brand-600 opacity-10 group-hover:opacity-15 transition" />
  <div className="relative z-10">
    <div className="text-5xl mb-3 group-hover:scale-110 transition">📋</div>
    <div className="font-bold text-slate-900 text-lg group-hover:text-brand-700 transition">Title</div>
    <div className="text-sm text-slate-600 mt-2 group-hover:text-slate-700">Subtitle</div>
  </div>
</Link>
```

---

### 8️⃣ Check-in Widget Template (Intern)
```jsx
<div className="bg-white/15 backdrop-blur rounded-2xl p-6 min-w-[260px] border border-white/20">
  <div className="text-xs uppercase font-bold opacity-80 tracking-wider mb-3">📍 Daily Check-in</div>

  {/* Checked in state */}
  <div className="flex items-center gap-3 text-emerald-100">
    <div className="text-4xl">✓</div>
    <div>
      <div className="font-bold text-lg">Checked in</div>
      <div className="text-xs opacity-75">Great work!</div>
    </div>
  </div>

  {/* OR Check-in Button */}
  <button className="w-full bg-white text-brand-700 hover:bg-blue-50 font-bold py-3 px-4 rounded-xl transition text-lg">
    ✓ Check In Now
  </button>
</div>
```

---

## 📏 Spacing & Sizing

### Padding (Tailwind equivalents)
| Size | Value | Usage |
|------|-------|-------|
| p-3 | 12px | Card padding (compact) |
| p-4 | 16px | Input field padding |
| p-5 | 20px | Card padding (standard) |
| p-6 | 24px | Card padding (spacious) |
| p-8 | 32px | Section padding |
| p-12 | 48px | Hero section padding |

### Border Radius
| Size | Utility | Usage |
|------|---------|-------|
| rounded-lg | 8px | Forms, inputs |
| rounded-xl | 12px | Cards, buttons |
| rounded-2xl | 16px | Hero sections, large components |
| rounded-full | 9999px | Badges, pills, circles |

### Gaps (Grid/Flex)
| Size | Utility | Usage |
|------|---------|-------|
| gap-2 | 8px | Tight spacing |
| gap-3 | 12px | Standard spacing |
| gap-4 | 16px | Column gaps |
| gap-6 | 24px | Large spacing |

---

## 🎯 Typography Scale

| Element | Class | Size | Weight |
|---------|-------|------|--------|
| Page Title | text-5xl | 48px | **bold** (700) |
| Section | text-3xl | 30px | **bold** (700) |
| Subsection | text-lg | 18px | **bold** (700) |
| Body | text-base | 16px | normal (400) |
| Secondary | text-sm | 14px | normal (400) |
| Label | text-xs | 12px | **bold** (700) |

---

## 🚀 Interactive States

### Hover Effects
```jsx
// Lift effect (cards)
className="hover:-translate-y-1 transition"

// Shadow increase
className="hover:shadow-lg transition"

// Text color change
className="group-hover:text-brand-700 transition"

// Scale on icon
className="group-hover:scale-110 transition"

// Opacity change
className="opacity-10 group-hover:opacity-15 transition"
```

### Focus States
```jsx
// Input focus
className="focus:ring-2 focus:ring-brand-500 focus:border-transparent"

// Link focus
className="focus:outline-none focus:ring-2 focus:ring-brand-500"
```

---

## 🌍 District & Region Styling

### District Badge
```jsx
<span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-100 text-amber-800 text-sm font-medium">
  📍 {districtName}
</span>
```

### Districts Available
1. **Guntur** - Primary district
2. **Ananthapur** - Secondary district

---

## 📱 Responsive Patterns

### Grid Layout
```jsx
// 2 columns mobile, 3 columns tablet, 4 columns desktop
<div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
  {/* Items */}
</div>
```

### Stack on Mobile
```jsx
<div className="grid grid-cols-1 md:grid-cols-2 gap-4">
  {/* Items */}
</div>
```

---

## 🎬 Animation Usage

### Fade In
```jsx
<div className="animate-fade-in">Content</div>
```

### Slide Up
```jsx
<div className="animate-slide-up">Content</div>
```

### Custom Hover Animation
```jsx
<div className="hover:shadow-lg hover:-translate-y-1 transition">
  Content
</div>
```

---

## ✅ Implementation Checklist

When building new pages:

- [ ] Use correct hero section template for your role
- [ ] Apply consistent color scheme
- [ ] Use KPI card template for metrics
- [ ] Form cards follow template pattern
- [ ] Tables have gradient headers
- [ ] Buttons use role-appropriate colors
- [ ] Badges use semantic colors
- [ ] Spacing follows grid (4px multiples)
- [ ] Typography uses scale properly
- [ ] Hover effects are consistent
- [ ] Responsive breakpoints work
- [ ] Accessibility is maintained

---

## 🎓 Quick Start Example

```jsx
// Page template
export default function NewPage() {
  return (
    <div className="space-y-6">
      {/* Hero */}
      <div className="rounded-2xl bg-gradient-to-br from-brand-600 via-brand-700 to-brand-900 text-white p-12 shadow-2xl overflow-hidden relative">
        <h1 className="text-5xl font-bold">Page Title</h1>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <KpiCard icon="📊" label="Metric" value={123} />
      </div>

      {/* Content Card */}
      <div className="card">
        <h2 className="font-bold text-lg mb-4">Section Title</h2>
        <p className="text-slate-600">Content here...</p>
      </div>
    </div>
  );
}
```

---

**Last Updated**: April 2026
**Design System**: v1.0
**Status**: Active ✅

For additional examples, see specific component files or the main UI_DESIGN_SYSTEM.md file.
