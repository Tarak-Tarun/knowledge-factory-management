# Quick Test Guide - Enhanced Curriculum Management

## Test Scenario Setup
- Admin Account: `admin@factory.local` / `admin123`
- Test Batch: Batch-01-Guntur (20 interns, Guntur district)
- Current Districts: Guntur

---

## Test 1: Districts from District Table ✅

### Steps
1. Login as `admin@factory.local`
2. Navigate to **Curriculum Mapping** page
3. In the "Create New Mapping" form, look at District dropdown
4. Verify:
   - [ ] Dropdown shows "Guntur"
   - [ ] Dropdown loaded from `/districts` API (check browser DevTools)
   - [ ] "+ New District" button visible

### Expected Results
- District dropdown populated with data from District table
- Shows existing districts

---

## Test 2: Create New District ✅

### Steps
1. On Curriculum Mapping page, click "+ New District" button
2. Enter district name: "Ananthapur"
3. Click "✓ Create"
4. Verify:
   - [ ] Success message shown
   - [ ] Form cleared
   - [ ] "Ananthapur" now appears in district dropdown
   - [ ] Can be selected in form

### Expected Results
- New district created
- Available immediately in dropdown
- No need to create batch first

---

## Test 3: Create Curriculum Mapping ✅

### Steps
1. Select Ananthapur from district dropdown
2. Select Week 1 from week input
3. Select a Frontend learning track (should auto-filter for Week 1)
4. Click "✨ Save Mapping"
5. Verify:
   - [ ] Success message shown
   - [ ] Mapping appears in "Active Mappings" table
   - [ ] Shows: Ananthapur | Week 1 | [Plan Name]

### Expected Results
- Mapping created successfully
- Appears in table with correct values

---

## Test 4: Edit Learning Track ✅

### Steps
1. In "Active Mappings" table, find the Ananthapur mapping
2. Click "✏️ Edit" button
3. Verify:
   - [ ] Learning Track column shows dropdown
   - [ ] Dropdown shows only Week 1 plans
   - [ ] Current plan is selected
4. Select a different plan (e.g., AI/ML for Week 1)
5. Click "✓ Save"
6. Verify:
   - [ ] Success message shown
   - [ ] Mapping updates in table
   - [ ] Shows new plan name

### Expected Results
- Can edit existing mapping without deleting
- Learning track changed successfully
- Table updates immediately

---

## Test 5: Cancel Edit ✅

### Steps
1. Click "✏️ Edit" on any mapping
2. Select different plan in dropdown
3. Click "✕ Cancel"
4. Verify:
   - [ ] Original plan still shown
   - [ ] Edit/Delete buttons back
   - [ ] No changes saved

### Expected Results
- Can cancel edit safely
- Changes discarded
- Original data preserved

---

## Test 6: Delete Mapping ✅

### Steps
1. In "Active Mappings" table, find a mapping
2. Click "🗑️ Delete"
3. Verify:
   - [ ] Confirmation not required
   - [ ] Success message shown
   - [ ] Mapping removed from table

### Expected Results
- Mapping deleted immediately
- Table updates without refresh

---

## Test 7: Districts from District Table (Admin Page) ✅

### Steps
1. Navigate to **District Management** page
2. Verify:
   - [ ] See grid with districts
   - [ ] "Guntur" card visible (Active, 1 batch)
   - [ ] "Ananthapur" card visible (Inactive, 0 batches)
   - [ ] Data loaded from `/districts` API

### Expected Results
- All districts from database shown
- Batch counts calculated correctly
- Cards display properly

---

## Test 8: Delete District (No Batches) ✅

### Steps
1. On District Management, find "Ananthapur" card
2. Verify:
   - [ ] "🗑️ Delete District" button visible
   - [ ] Shows 0 batches (Inactive)
3. Click delete button
4. Verify:
   - [ ] Confirmation dialog appears
   - [ ] Shows "Are you sure..."
5. Click "Yes, Delete"
6. Verify:
   - [ ] Success message shown
   - [ ] Ananthapur card removed
   - [ ] No longer in Curriculum Mapping dropdown

### Expected Results
- Can delete districts with no batches
- Confirmation prevents accidents
- Data updated across app

---

## Test 9: Cannot Delete District (With Batches) ✅

### Steps
1. On District Management, try to delete "Guntur"
2. Verify:
   - [ ] "🗑️ Delete District" button is NOT visible
   - [ ] Shows "Active" status with batch count
3. Try to delete via curl/API:
   ```bash
   curl -X DELETE http://localhost:8000/api/districts/{guntur_id}
   ```
4. Verify:
   - [ ] API returns 400 error
   - [ ] Error message: "Cannot delete district with 1 batch(es)"

### Expected Results
- Cannot delete districts with active batches
- API prevents deletion
- Error message explains why

---

## Test 10: Create District from District Page ✅

### Steps
1. On District Management, click "➕ Add New District"
2. Enter: "Vizag"
3. Click "✓ Create District"
4. Verify:
   - [ ] Success message shown
   - [ ] Form cleared
   - [ ] "Vizag" appears in grid
   - [ ] Appears in Curriculum Mapping dropdown

### Expected Results
- Can create districts from either page
- Available immediately everywhere

---

## Test 11: Complete Flow ✅

### Steps
```
1. Curriculum Mapping → Create "Chennai" district
2. District Management → Verify Chennai appears in grid
3. Curriculum Mapping → Map Chennai to Week 1 plan
4. Verify in Active Mappings table
5. Click Edit → Change to Week 2 plan
6. ERROR: Should show "Plan is for week X, not week Y"
7. Try Week 1 plan again → Save succeeds
8. Delete mapping from table
9. District Management → Delete Chennai district
10. Verify removed from both pages
```

### Expected Results
- All operations work together
- Data consistent across pages
- Error handling works properly

---

## Browser DevTools Checks

### Network Tab
- [ ] `GET /districts` called on page load
- [ ] `GET /district-plan-mapping` called
- [ ] `GET /plans` called
- [ ] `POST /districts` on create
- [ ] `PATCH /district-plan-mapping/{id}` on update
- [ ] `DELETE /districts/{id}` on delete

### Console
- [ ] No JavaScript errors
- [ ] No 404 errors
- [ ] No API errors (all 200/201/204)

---

## Edge Cases

### Test: Duplicate District Name
1. Try to create district "Guntur" again
2. Should show: "District 'Guntur' already exists"

### Test: Empty District Name
1. Try to create district with empty name
2. Should show: "District name cannot be empty"

### Test: Invalid Plan Week
1. Select Week 1, but try to map Week 2 plan
2. Should show: "Plan is for week 2, not week 1"

### Test: Network Error
1. Disable internet
2. Try to create/update/delete
3. Should show proper error message
4. Should allow retry

---

## Success Indicators

✅ All tests pass when:
- Districts load from API
- Learning tracks are editable
- Delete requires confirmation
- Error messages show properly
- Data syncs across pages
- No console errors
- API calls correct

---

**Testing Date**: April 26, 2026
**Status**: Ready to Test
