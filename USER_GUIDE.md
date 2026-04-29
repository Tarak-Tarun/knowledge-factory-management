# 📖 User Guide - Knowledge Factory Admin

Quick reference guide for using the new Admin features.

---

## 🔑 Admin Login

```
URL: http://localhost:5173
Email: pravalikan@coastalseven.com
Password: Pass@123
```

---

## 🗂️ Main Navigation

Once logged in as Admin, you'll see the sidebar with:

```
🏠 Dashboard          → Overview of all programs
📍 Districts          → Manage districts (NEW)
📚 Batches            → Create & view batches
👤 Technical Leads    → Manage TL assignments
📋 Weekly Plans       → Curriculum management
🗺 Curriculum Mapping → District-specific paths
📣 Announcements      → Post updates
🎓 Placement          → Placement readiness
```

---

## 📍 Districts Management

### Accessing Districts
**Option 1**: Sidebar → 📍 Districts
**Option 2**: Dashboard → 📍 Districts button

### What You'll See
A dashboard showing:
- 🏘️ **Guntur** - Primary district card
- 🏞️ **Ananthapur** - Secondary district card

Each card displays:
- District name & emoji
- Number of active batches
- Quick status indicator
- Summary table of all districts

### Managing Districts
**Current Capabilities**:
- View active districts
- See batch counts per district
- Monitor district status
- Understand regional distribution

**Future Features**:
- Add new districts
- Modify district settings
- Archive districts
- Regional analytics

---

## 📚 Batch Management

### Accessing Batches
**Sidebar**: 📚 Batches
**Dashboard**: ✨ New Batch button

### Creating a Batch

**Step 1**: Click **✨ New Batch** button

**Step 2**: Fill in batch details
```
Batch Name: "Guntur Cohort 2026-Spring"
District:   [Dropdown] → Select "Guntur" or "Ananthapur"
Start Date: 2026-05-01
Duration:   8 weeks
Tech Lead:  [Optional] Select from dropdown
```

**Step 3**: Click **✨ Create Batch**

✅ Batch created with "Multi-Stack" setting
➡️ Tech stack will be assigned after interns are uploaded

### Viewing Batch Details

**Step 1**: Go to **📚 Batches**

**Step 2**: **Click on any batch row** to see details

**Step 3**: View batch details page showing:

#### 📊 Tech Stack Distribution
Shows breakdown of interns by track:
```
├─ Frontend:    5 interns (25%)  ████████░░░░░░░░░░░
├─ Backend:     4 interns (20%)  ████████░░░░░░░░░░░
├─ AI/ML:       6 interns (30%)  ██████████░░░░░░░░░
├─ Data Sci:    3 interns (15%)  ███████░░░░░░░░░░░░
└─ Full Stack:  2 interns (10%)  ██░░░░░░░░░░░░░░░░░
```

#### 📈 Visual Representations
- **Distribution Bar Charts**: Percentage breakdown
- **Tech Stack Cards**: Individual counts with percentages
- **Learning Tracks**: Available curriculum for each

#### 📋 Batch Information
- Batch name & district
- Start date & duration
- Current week progress
- Total interns count

### Batch Workflow

```
1. Create Batch (Tech Stack = "Multi-Stack")
                ↓
2. Upload Interns (with capability assessment)
                ↓
3. System Segregates by Tech Stack
   - Analyzes intern skills
   - Assigns to: Frontend, Backend, AI/ML, Data Science, Full Stack
                ↓
4. Assign Learning Paths (via Curriculum Mapping)
                ↓
5. Monitor Progress (dashboards, reports)
                ↓
6. Generate Placement Reports
```

---

## 🗺️ Curriculum Mapping

### Purpose
Customize learning paths per district and week

### Accessing
**Sidebar**: 🗺 Curriculum Mapping

### Creating a Mapping

**Step 1**: Click **✨ Save Mapping** or form at top

**Step 2**: Select details
```
District:        [Guntur / Ananthapur]
Week:            [1-8]
Learning Track:  [Frontend / Backend / AI/ML / Data Science]
```

**Step 3**: View active mappings table

### Example
```
Guntur, Week 1 → Frontend: Week 1: HTML, CSS & Responsive Design
Guntur, Week 2 → Frontend: Week 2: JavaScript & DOM Manipulation
Ananthapur, Week 1 → AI/ML: Week 1: Python & Data Fundamentals
```

---

## 📊 Dashboard Overview

The main admin dashboard shows:

### KPI Cards (Top)
```
👥 Total Interns     → Count across all programs
🎯 Technical Leads   → Number of TLs
📚 Active Batches    → Running programs
🏙️ Districts         → Active regions
```

### Placement Readiness
Shows distribution:
```
✓ READY         → Interns placement-ready
! BORDERLINE    → Need improvement
✕ NOT_READY     → Need support
```

Progress bar shows percentage ready

### District Distribution
Bar chart showing:
```
📍 Guntur        → X interns (Y%)
📍 Ananthapur    → X interns (Y%)
```

### Batch Comparison Table
Sortable table with:
- Batch name
- District
- Tech stack
- Start date
- Current week
- Interns count
- Avg score

---

## 🎓 Tech Stack Assignment Strategy

### How It Works

**Before**: Batches created with specific tech stacks
**Now**: Batches created with "Multi-Stack"

### Benefits
✅ Flexibility to accommodate diverse interns
✅ Automatic segregation based on capabilities
✅ Fair distribution across all tech tracks
✅ Optimized learning paths per intern

### Assignment Process

1. **Batch Creation**
   - Tech stack set to "Multi-Stack"
   - Ready for diverse talent

2. **Intern Upload**
   - Assessment during onboarding
   - Skills evaluation
   - Capability matching

3. **Auto-Segregation**
   - **Frontend**: UI/UX specialists, React experts
   - **Backend**: Server-side, API specialists
   - **AI/ML**: Machine learning, data specialists
   - **Data Science**: Analytics, data modeling
   - **Full Stack**: Multiple competencies

4. **Curriculum Mapping**
   - Track-specific weekly plans
   - District customizations
   - Progression tracking

---

## 📱 Quick Actions

### From Dashboard
- **✨ New Batch** → Create batch immediately
- **📣 Announce** → Post announcement to all
- **📍 Districts** → Jump to district management

### From Batches Page
- **✨ New Batch** → Create batch
- **Click any batch** → View details & tech stack
- **See progress** → Visual week tracker

### From Districts Page
- **View cards** → See all districts
- **Check summary** → Active batch counts
- **Monitor status** → Regional distribution

---

## 🔍 Finding Information

### Find a specific batch
1. Go to **📚 Batches**
2. Scroll or use filters
3. Click on batch name

### Find district info
1. Go to **📍 Districts**
2. View district cards with batch counts
3. Check summary table below

### Find placement status
1. **Dashboard** shows placement readiness
2. **Placement** page has detailed reports

### Find curriculum details
1. Go to **🗺 Curriculum Mapping**
2. View active mappings
3. See what each district is following

---

## ⚙️ Settings & Configuration

### Tech Stack Options
Available learning tracks:
- Frontend
- Backend
- AI/ML
- Data Science
- Full Stack

### Districts
Current regions:
- 🏘️ Guntur (Primary)
- 🏞️ Ananthapur (Secondary)

### Batch Duration
- Default: 8 weeks
- Customizable: 1-12 weeks

---

## 🎯 Common Tasks

### Task: View interns in a batch by tech stack
1. Go to **📚 Batches**
2. Click batch name
3. Scroll to "Tech Stack Distribution"
4. See count per track

### Task: Create batch for Guntur
1. Go to **📚 Batches**
2. Click **✨ New Batch**
3. Select "Guntur" from district dropdown
4. Fill other details
5. Submit

### Task: Map curriculum for Ananthapur Week 3
1. Go to **🗺 Curriculum Mapping**
2. Select "Ananthapur" district
3. Select "Week 3"
4. Choose learning track
5. Click **✨ Save Mapping**

### Task: Check placement readiness
1. **Dashboard** → Shows readiness distribution
2. View stacked progress bar
3. See counts for Ready/Borderline/Not Ready

---

## 🆘 Troubleshooting

### Can't create a batch
✓ Check: District dropdown has "Guntur" and "Ananthapur"
✓ Check: All required fields filled
✓ Check: Valid date selected

### Can't see batch details
✓ Check: You clicked on batch row (not action buttons)
✓ Check: Batch exists in system
✓ Check: You have admin permissions

### Missing district
✓ Contact: Dev team to add new districts
✓ Available: Guntur and Ananthapur only (for now)

### Tech stack not showing
✓ Check: Batch details page loads
✓ Check: Interns assigned to batch
✓ Contact: Dev team for backend data

---

## 📞 Support

For issues or questions:
1. Check this guide first
2. Review design documentation:
   - `COASTALSEVEN_BRANDING.md`
   - `UI_DESIGN_SYSTEM.md`
   - `DESIGN_REFERENCE.md`
3. Contact development team

---

## 🎨 Visual Reference

### CoastalSeven Brand Colors
```
Teal (Primary):   #16BAAD ████ (Admin hero sections)
Navy (Secondary): #063342 ████ (Dark navy accents)
Green:            #16a34a ████ (TL sections)
Purple:           #a855f7 ████ (Intern sections)
```

### Icons Used
```
🏠 Dashboard       📊 Analytics     🎓 Placement
📍 Districts       👥 Interns       ⭐ Scores
📚 Batches         ✏️ Updates       📋 Plans
👤 Team Leads      🗺 Mapping       📣 Announcements
```

---

## ✅ Checklist for Admins

Setting up a new program:
- [ ] Create batch (select district)
- [ ] Assign Technical Lead
- [ ] Configure curriculum mapping
- [ ] Post announcements
- [ ] Monitor progress via dashboard
- [ ] View tech stack distribution
- [ ] Track placement readiness
- [ ] Generate reports as needed

---

**Last Updated**: April 2026
**Version**: 1.0
**Status**: Ready for Use ✅

For technical details, see COASTALSEVEN_BRANDING.md
