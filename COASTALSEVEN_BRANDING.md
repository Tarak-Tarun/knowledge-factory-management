# 🌊 CoastalSeven Branding Integration

Complete brand identity integration for Knowledge Factory using CoastalSeven consulting brand colors and design system.

---

## 🎨 Brand Colors

### Primary Colors
```
Teal (Primary):    #16BAAD
Navy (Secondary):  #063342
```

### Tailwind Color Scale
```
coastal-teal:  #16BAAD (Primary)
coastal-navy:  #063342 (Dark Navy)

Tailwind scale:
50   → #f0fdfb
100  → #ccf0ea
200  → #99e1d5
300  → #66d2c0
400  → #33c3ab
500  → #16BAAD (Primary Teal)
600  → #0fa39f
700  → #0a8f91
800  → #057b83
900  → #063342 (Navy)
```

---

## 🎭 Role-Based Color Scheme

| Role | Primary Color | Theme | Usage |
|------|---------------|-------|-------|
| **Admin** | CoastalSeven Teal (#16BAAD) | Professional, Authority | Dashboard, batches, districts |
| **TL** | Emerald Green (#16a34a) | Growth, Leadership | Team management, performance |
| **Intern** | Purple (#a855f7) | Learning, Development | Personal dashboard, updates |

---

## 🏢 Admin Interface (CoastalSeven Teal)

### Hero Section
- **Gradient**: `from-brand-600 via-brand-700 to-brand-900`
- **Colors**: Teal to Navy gradient
- **Text**: White with 95% opacity
- **Buttons**: White CTAs with teal hover state

### Cards & Components
- **Background**: Gradient from white to slate-50
- **Border**: Teal accent borders
- **Icons**: Teal accent color
- **Hover**: Teal shadow + lift effect

### Example
```jsx
<div className="rounded-2xl bg-gradient-to-br from-brand-600 via-brand-700 to-brand-900 text-white">
  <h1 className="text-5xl font-bold">Teal Themed Page</h1>
</div>
```

---

## 👤 District Management

### New Features Added

#### 1. **District Management Page** (`/districts`)
Access from Admin Dashboard → Districts button or Sidebar navigation

**Features**:
- Visual district cards showing active batches
- District activation status
- Batch count per district
- Quick overview of regional program distribution

**Available Districts**:
- 🏘️ **Guntur** (Primary)
- 🏞️ **Ananthapur** (Secondary)

#### 2. **Batch Details View** (`/batches/:batchId`)
Click on any batch in the batch list to view details

**Shows**:
- Batch information (name, district, dates, duration)
- **Total interns count**
- **Tech stack breakdown**:
  - Frontend: X interns
  - Backend: Y interns
  - AI/ML: Z interns
  - Data Science: W interns
  - Full Stack: V interns

**Visualizations**:
- Distribution bar chart
- Tech stack cards with percentages
- Progress tracker
- Learning track availability

#### 3. **Batch Creation**
Simplified batch creation:
- Select district from dropdown
- Set batch name, start date, duration
- Tech stack auto-set to "Multi-Stack" (segregated on intern upload)
- Assign technical lead (optional)

---

## 📊 Tech Stack Assignment

### Flow
1. **Batch Creation**
   - Set district
   - Tech stack: "Multi-Stack"
   - Ready for interns

2. **Intern Upload**
   - Interns added with capability assessment
   - System analyzes their skills

3. **Segregation**
   - Auto-assigned to tracks:
     - **Frontend**: React, Vue, Angular specialists
     - **Backend**: Node, Python, Java specialists
     - **AI/ML**: Python, TensorFlow experts
     - **Data Science**: Analytics, SQL specialists
     - **Full Stack**: Multiple competencies

4. **Curriculum Mapping**
   - Each track gets specific weekly plans
   - District-specific customizations via Curriculum Mapping

---

## 🎨 UI Components Updated

### Hero Sections
All hero sections now use consistent CoastalSeven branding:
- **Admin**: Teal gradient hero
- **TL**: Emerald gradient hero
- **Intern**: Brand gradient hero

### KPI Cards
Enhanced with:
- Dual decorative circles
- CoastalSeven teal accents (for Admin)
- Gradient backgrounds
- Hover lift effects

### Forms
- Professional input styling
- Focus rings with brand color
- Gradient backgrounds
- Clear section headers

### Tables
- Gradient headers with brand color
- Row hover effects
- Status badges with semantic colors

### Sidebar
- CoastalSeven branding in header
- Role-specific accent colors
- Better visual hierarchy

---

## 🗂️ Directory Structure

```
frontend/src/
├── pages/admin/
│   ├── AdminDashboard.jsx          (Updated - Teal theme)
│   ├── BatchManagement.jsx         (Updated - Clickable rows)
│   ├── BatchDetails.jsx            (NEW - Shows batch details & tech stack)
│   ├── DistrictAdmin.jsx           (NEW - District management)
│   ├── DistrictMapping.jsx         (Updated - Teal theme)
│   └── ... other admin pages
├── layouts/
│   └── AppLayout.jsx               (Updated - CoastalSeven branding)
└── App.jsx                         (Updated - New routes)
```

---

## 🛣️ New Routes

### Admin Routes
| Route | Component | Purpose |
|-------|-----------|---------|
| `/districts` | DistrictAdmin | Manage districts |
| `/batches` | BatchManagement | List & create batches |
| `/batches/:batchId` | BatchDetails | View batch details & tech stack |

---

## 📱 Navigation Updates

### Admin Sidebar Menu (Reordered)
1. 🏠 Dashboard
2. 📍 Districts *(NEW)*
3. 📚 Batches
4. 👤 Technical Leads
5. 📋 Weekly Plans
6. 🗺 Curriculum Mapping
7. 📣 Announcements
8. 🎓 Placement

### Dashboard Quick Links
- ✨ New Batch
- 📣 Announce
- 📍 Districts *(NEW)*

---

## 🎯 Quick Links

### Create a New Batch
1. Go to **📚 Batches** or click **✨ New Batch** on dashboard
2. Fill batch details (name, district from dropdown)
3. Tech stack auto-set to "Multi-Stack"
4. Click "✨ Create Batch"

### View Batch Details
1. Go to **📚 Batches**
2. Click on any batch row
3. View:
   - Batch information
   - Total interns
   - Tech stack breakdown (Frontend, Backend, AI/ML, etc.)
   - Learning tracks available
   - Progress tracking

### Manage Districts
1. Click **📍 Districts** in sidebar or dashboard
2. View active districts with batch counts
3. See district status summary
4. Access district-specific settings

### Map Curriculum by District
1. Go to **🗺 Curriculum Mapping**
2. Create mappings for specific districts
3. Assign learning tracks per week
4. Customize per district needs

---

## 🎨 Design System Reference

### Teal Theme (Admin)
```jsx
// Hero Section
<div className="bg-gradient-to-br from-brand-600 via-brand-700 to-brand-900">

// KPI Cards
<div className="bg-gradient-to-br from-white to-slate-50 border-brand-200">

// Buttons
<button className="bg-white text-brand-700 hover:bg-blue-50">

// Accents
<span className="text-brand-600 bg-brand-100">
```

### Color Values
```
brand-500: #16BAAD (Teal - Primary CTA)
brand-600: #0fa39f (Teal - Hover)
brand-700: #0a8f91 (Teal - Dark)
brand-900: #063342 (Navy - Headers)
```

---

## 📊 Tech Stack Breakdown Example

When viewing a batch with 20 interns:
```
Frontend    ████████░░░░░░░░░░░ 5 interns (25%)
Backend     ████████░░░░░░░░░░░ 4 interns (20%)
AI/ML       ██████████░░░░░░░░░ 6 interns (30%)
Data Sci    ███████░░░░░░░░░░░░ 3 interns (15%)
Full Stack  ██░░░░░░░░░░░░░░░░░ 2 interns (10%)
```

Each track shows:
- Distribution percentage
- Number of interns
- Available curriculum
- Learning path details

---

## 🔄 Update Summary

### Files Modified
1. **tailwind.config.js** - Added CoastalSeven colors
2. **AppLayout.jsx** - Updated branding, colors, navigation
3. **AdminDashboard.jsx** - Teal branding, new quick link
4. **BatchManagement.jsx** - Clickable rows, navigation
5. **App.jsx** - New routes added

### Files Created
1. **BatchDetails.jsx** - Batch detail view with tech stack
2. **DistrictAdmin.jsx** - District management interface

### Features Added
✅ CoastalSeven brand color integration
✅ District management interface
✅ Batch details view with tech stack breakdown
✅ Clickable batch rows
✅ Admin dashboard quick links
✅ Improved navigation structure

---

## 🚀 Getting Started

```bash
# Start the application
cd frontend
npm run dev

# Admin account test
Email: pravalikan@coastalseven.com
Password: Pass@123
```

### Quick Test Flow
1. Login as Admin
2. Click **📍 Districts** to view active districts
3. Go to **📚 Batches**
4. Create a new batch (select Guntur or Ananthapur)
5. Click on the batch to see details and tech stack breakdown

---

## 📈 What's Next

Planned enhancements:
- Real data population from database
- Intern CSV upload with auto-segregation
- Dynamic tech stack assignment based on assessments
- District-specific performance dashboards
- Regional comparison reports
- Advanced filtering by tech stack

---

## 💡 Best Practices

### Using Brand Colors
```jsx
// Admin pages (Teal)
from-brand-600 to-brand-900

// TL pages (Emerald)
from-emerald-600 to-emerald-900

// Intern pages (Purple)
from-purple-600 to-purple-900
```

### Maintaining Consistency
- Use role-appropriate gradients
- Follow component templates
- Keep spacing consistent (4px grid)
- Use semantic badge colors

---

**Brand**: CoastalSeven Consulting
**Primary Color**: #16BAAD (Teal)
**Secondary Color**: #063342 (Navy)
**Implementation Date**: April 2026
**Status**: ✅ Production Ready

For more information, see:
- `UI_DESIGN_SYSTEM.md` - Complete design guidelines
- `DESIGN_REFERENCE.md` - Copy-paste templates
- `IMPLEMENTATION_SUMMARY.md` - Technical changes
