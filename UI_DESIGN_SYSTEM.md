# 🎨 Knowledge Factory - UI Design System

## Overview
Professional, cohesive design system applied across all user roles (Admin, TL, Intern) with unified color palette, typography, and component patterns.

---

## 🎭 Role-Based Design

### 1. **Administrator (Blue Theme)**
- **Primary Color**: `brand-600` to `brand-900` (Blue)
- **Sidebar Gradient**: `from-brand-800 to-brand-950`
- **Accent**: `text-brand-300`
- **Hero Sections**: Large, commanding 5xl headers
- **Key Pages**:
  - Admin Dashboard: Program Control Center
  - Batch Management: Create & Configure Batches
  - District Mapping: District Learning Paths

### 2. **Technical Lead (Emerald Theme)**
- **Primary Color**: `emerald-600` to `emerald-900` (Green)
- **Sidebar Gradient**: `from-emerald-800 to-emerald-950`
- **Accent**: `text-emerald-300`
- **Key Pages**:
  - TL Dashboard: Team Performance Hub
  - Performance tracking with emerald progress bars
  - Real-time risk indicators

### 3. **Intern (Purple/Brand Theme)**
- **Primary Color**: `brand-500` to `brand-900` (Blue)
- **Sidebar Gradient**: `from-purple-800 to-purple-950`
- **Accent**: `text-purple-300`
- **Key Pages**:
  - Intern Dashboard: Personalized journey tracking
  - Daily check-in widget with check-in status
  - Quick access to learning resources

---

## 🎨 Color Palette

### Primary Brand Colors
```
brand-50:  #eff6ff
brand-100: #dbeafe
brand-200: #bfdbfe
brand-300: #93c5fd
brand-400: #60a5fa
brand-500: #3b82f6 (Primary)
brand-600: #2563eb (Dark Primary)
brand-700: #1d4ed8 (Darker)
brand-800: #1e40af
brand-900: #1e3a8a (Darkest)
```

### Role-Specific Accents
- **Admin**: `admin-600` (#0369a1) - Sky Blue
- **Intern**: `intern-600` (#9333ea) - Purple
- **TL**: `tl-600` (#15803d) - Green

---

## 📐 Component Design Patterns

### Hero Sections
- **Height**: Full width container with 12px padding
- **Typography**:
  - Label: xs uppercase, tracking-wider, opacity-80
  - Title: 5xl font-bold, leading-tight
  - Subtitle: base font, max-w-2xl, opacity-95
- **Background**:
  - Gradient: `from-[color]-600 via-[color]-700 to-[color]-900`
  - SVG overlay pattern at 10% opacity
  - Shadow: `shadow-2xl`
- **Buttons**:
  - CTA: `bg-white text-[color]-700 hover:bg-blue-50`
  - Secondary: `bg-white/20 hover:bg-white/30 backdrop-blur`

### KPI Cards
- **Layout**: Grid 2-4 columns, 4px gap
- **Container**:
  - Background: `from-white to-slate-50` gradient
  - Border: `border-slate-200`
  - Shadow: `shadow-md hover:shadow-lg`
  - Hover: `-translate-y-1 transition`
- **Content**:
  - Icon: 3xl, large visual emphasis
  - Label: xs uppercase, bold, tracking-wide
  - Value: 4xl bold, text-slate-900
- **Decorations**:
  - Background circle: `w-24 h-24 -right-6 -top-6 opacity-10`
  - Bottom circle: `w-32 h-32 -right-10 -bottom-10 opacity-5`

### Cards & Panels
- **Border Radius**: `rounded-xl` (slightly more rounded)
- **Padding**: `p-5` to `p-6`
- **Borders**: `border-slate-200` or role-specific colors
- **Shadows**: `shadow-md` with hover to `shadow-lg`
- **Hover Effects**: `-translate-y-1` for lift effect

### Tables
- **Header**:
  - Background: `from-brand-50 to-blue-50` gradient
  - Border: `border-b-2 border-brand-200`
- **Rows**:
  - Hover: `hover:bg-brand-50 transition`
  - Padding: `px-6 py-4`
- **Data**:
  - Font weight varies: `font-semibold` for names
  - Badges for status/tags
  - Inline flex for structured info

### Forms
- **Container**:
  - Border: `border-2 border-brand-200`
  - Background: `from-white to-blue-50` gradient
- **Labels**:
  - Size: `text-sm`
  - Weight: `font-bold`
  - Color: `text-slate-700`
- **Inputs**:
  - Padding: `px-4 py-3`
  - Border: `border-slate-200`
  - Focus: `focus:ring-2 focus:ring-brand-500 focus:border-transparent`
  - Border Radius: `rounded-lg`
- **Buttons**:
  - Primary: `bg-brand-600 hover:bg-brand-700`
  - Secondary: `bg-slate-200 hover:bg-slate-300`
  - Padding: `py-3 px-4 text-lg` for form buttons

### Sidebar Navigation
- **Active State**:
  - Background: `bg-white/25 backdrop-blur`
  - Text: `text-white font-medium`
  - Shadow: `shadow-lg`
- **Inactive State**:
  - Background: `transparent`
  - Text: `text-slate-200 hover:text-white`
  - Hover: `hover:bg-white/15`
- **Navigation Labels**:
  - Size: `text-xs uppercase`
  - Color: `text-white/50`
  - Letter-spacing: `tracking-wider`

---

## 🔤 Typography

### Headings
- **H1 (Page Title)**: `text-5xl font-bold`
- **H2 (Section)**: `text-3xl font-bold` or `text-2xl font-semibold`
- **H3 (Subsection)**: `text-lg font-bold`

### Body
- **Primary**: `text-base` (16px)
- **Secondary**: `text-sm` (14px)
- **Caption**: `text-xs` (12px)

### Weights
- **Bold**: `font-bold` (700)
- **Semibold**: `font-semibold` (600)
- **Medium**: `font-medium` (500)
- **Regular**: `font-normal` (400)

---

## 🌍 Districts (Andhra Pradesh)

Two districts are configured:
1. **Guntur** - Primary district
2. **Ananthapur** - Secondary district

### Tech Stack Assignment
- **At Batch Creation**: Set to `Multi-Stack` (no specific tech stack)
- **After Intern Upload**: Segregated based on intern capabilities
  - Frontend
  - Backend
  - AI/ML
  - Data Science
  - Full Stack (others)

---

## 🎬 Animations & Transitions

### Defined Animations
```tailwind
animation: {
  'fade-in': 'fadeIn 0.3s ease-in',
  'slide-up': 'slideUp 0.4s ease-out',
}

keyframes: {
  fadeIn: {
    '0%': { opacity: '0' },
    '100%': { opacity: '1' },
  },
  slideUp: {
    '0%': { transform: 'translateY(10px)', opacity: '0' },
    '100%': { transform: 'translateY(0)', opacity: '1' },
  },
}
```

### Common Transitions
- Hover effects: `hover:shadow-lg hover:-translate-y-1 transition`
- Button states: `hover:bg-[color] transition`
- Text color: `group-hover:text-brand-700`

---

## 🎯 Design Principles

1. **Consistency**: Same component patterns across all roles
2. **Hierarchy**: Clear visual hierarchy with size and color
3. **Accessibility**: Good contrast ratios, clear focus states
4. **Responsiveness**: Mobile-first, grid layouts scale properly
5. **Micro-interactions**: Subtle hover and focus effects
6. **Visual Balance**: White space, padding consistency
7. **Professional**: Clean, modern aesthetic suitable for enterprise

---

## 📱 Responsive Breakpoints

- **Mobile**: `grid-cols-1` (single column)
- **Tablet**: `md:grid-cols-2` (two columns)
- **Desktop**: `lg:grid-cols-3 lg:grid-cols-4` (three to four columns)

---

## 🔄 Usage Examples

### Admin Dashboard
```jsx
// Hero section with blue theme
<div className="rounded-2xl bg-gradient-to-br from-brand-600 via-brand-700 to-brand-900 text-white p-12 shadow-2xl">
  <h1 className="text-5xl font-bold">Program Control Center</h1>
</div>

// KPI Cards with gradient backgrounds
<div className="grid grid-cols-2 md:grid-cols-4 gap-4">
  <KpiCard icon="👥" label="Total Interns" value={count} />
</div>
```

### TL Dashboard
```jsx
// Emerald hero section
<div className="rounded-2xl bg-gradient-to-br from-emerald-500 via-emerald-600 to-emerald-900">
  <h1>Team Performance Hub</h1>
</div>
```

### Intern Dashboard
```jsx
// Check-in widget
<div className="bg-white/15 backdrop-blur rounded-2xl p-6 border border-white/20">
  <button className="bg-white text-brand-700 font-bold py-3 px-4 rounded-xl">
    ✓ Check In Now
  </button>
</div>
```

---

## ✅ Implementation Checklist

- [x] Unified color system across all roles
- [x] Professional hero sections with SVG patterns
- [x] Enhanced KPI cards with gradients
- [x] Cohesive form styling
- [x] Improved table layouts
- [x] Sidebar refinements
- [x] Animation definitions
- [x] Mobile responsiveness
- [x] Accessibility standards
- [x] District configuration (Guntur, Ananthapur)
- [x] Multi-stack tech assignment strategy

---

**Last Updated**: April 2026
**Design System Version**: 1.0
**Status**: Production Ready ✅
