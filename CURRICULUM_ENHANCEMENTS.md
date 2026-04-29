# Curriculum & District Management Enhancements

## Summary
Three critical enhancements have been implemented for the Curriculum Mapping and District Admin pages:

1. ✅ **Districts populate from district table** - All district dropdowns now fetch from `/districts` API
2. ✅ **Learning track is updatable** - Administrators can edit existing curriculum mappings
3. ✅ **Delete districts from districts page** - Districts without batches can be deleted with confirmation

---

## Enhancement 1: Districts from District Table ✅

### Location
- `frontend/src/pages/admin/DistrictMapping.jsx`
- `frontend/src/pages/admin/DistrictAdmin.jsx`

### Changes
**Before**:
- Districts were derived from batch records
- District dropdown only showed districts with existing batches
- No way to pre-create districts

**After**:
- Districts fetched from `/districts` API endpoint
- All created districts appear immediately
- Districts don't require batches to exist
- Can create district and then create batch later

### API Integration
```javascript
// Fetch districts from dedicated endpoint
const [d] = await api.get('/districts')
setDistricts(d.data)  // Direct from District table
```

### User Flow
1. Admin goes to Curriculum Mapping page
2. District dropdown shows all districts from District table
3. Admin can click "+ New District" to create new ones
4. New districts appear instantly in dropdown
5. Admin can map any district to any learning track

---

## Enhancement 2: Updatable Learning Tracks ✅

### Location
- `frontend/src/pages/admin/DistrictMapping.jsx`
- `backend/app/api/v2.py` - New PATCH endpoint

### Backend Changes
**New Endpoint**: `PATCH /district-plan-mapping/{mapping_id}`

```python
@router.patch("/district-plan-mapping/{mapping_id}", response_model=DistrictPlanMappingOut)
def update_district_mapping(
    mapping_id: UUID,
    payload: DistrictPlanMappingIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    # Update the learning track for existing mapping
    # Validates plan matches the week number
    # Returns updated mapping
```

### Frontend Changes

**Edit Mode**:
- Each mapping row has Edit/Delete buttons
- Click Edit → inline dropdown appears
- Dropdown auto-filters to plans for that week
- Select new plan → Save button appears
- Save/Cancel buttons replace Edit/Delete

**Before**:
```
| District | Week | Learning Track | Action |
| Guntur   | 1    | Frontend Plan  | Delete |
```

**After**:
```
| District | Week | Learning Track          | Actions        |
| Guntur   | 1    | [Dropdown for week 1]  | Save   Cancel  |
| Guntur   | 1    | Frontend Plan           | Edit   Delete  |
```

### User Flow
1. Admin navigates to Curriculum Mapping
2. Views all active mappings in table
3. Clicks "Edit" button on any mapping
4. Learning Track column shows dropdown
5. Dropdown auto-filters to plans for that week
6. Admin selects new plan
7. Clicks "Save" to update
8. Page refreshes with updated data
9. Success message shown

### Validation
- Plan must match the mapping's week number
- Cannot select plan from different week
- Error messages shown if validation fails

---

## Enhancement 3: Delete Districts ✅

### Location
- `frontend/src/pages/admin/DistrictAdmin.jsx`
- `backend/app/api/v2.py` - DELETE endpoint (already exists)

### Changes

**Before**:
- Districts were implicit (derived from batches)
- No delete functionality
- No way to remove districts

**After**:
- Districts explicitly managed in dedicated page
- Delete button available for districts without batches
- Confirmation dialog prevents accidental deletion
- Proper error handling if district has batches

### Safety Features

1. **Cannot Delete If Has Batches**
   - API returns 400 error if district has active batches
   - Frontend shows error message
   - User must delete batches first

2. **Confirmation Dialog**
   - Click "Delete District" → Confirmation prompt
   - Must confirm action
   - Can cancel to abort deletion

3. **Visual Indicators**
   - Active districts (with batches) → No delete button
   - Inactive districts (no batches) → Delete button shown
   - Confirmation prompt shows clearly

### User Flow
1. Admin goes to District Management page
2. Sees all districts from District table
3. Each inactive district shows "Delete District" button
4. Click button → Confirmation dialog appears
5. Confirm → District deleted from database
6. Success message shown
7. Grid updates automatically
8. If district has batches → Error message shown

### API Response Codes
```
200 OK - District deleted successfully
400 Bad Request - "Cannot delete district with X batch(es)"
404 Not Found - District doesn't exist
```

### Frontend Error Handling
```javascript
try {
  await api.delete(`/districts/${districtId}`)
  // Show success message
  load()  // Refresh data
} catch (e) {
  // Show error: "Cannot delete district with 2 batch(es)"
}
```

---

## Database Impact

### No Schema Changes Required
- District table already exists
- No migrations needed
- Backward compatible with existing batches

### Data Integrity
- District deletion only allowed if no FK references
- Foreign key constraints enforced at database level
- Cascading delete NOT enabled (prevents accidents)

---

## Complete User Workflows

### Workflow 1: Create District and Map Curriculum
```
1. Go to Curriculum Mapping
2. Click "+ New District"
3. Enter "Hyderabad" → Create
4. Hyderabad appears in district dropdown
5. Select Hyderabad, Week 1, Frontend Plan
6. Save Mapping
7. Verify in Active Mappings table
```

### Workflow 2: Update Existing Mapping
```
1. Go to Curriculum Mapping
2. View Active Mappings table
3. Guntur Week 1 → Frontend Plan
4. Click "Edit"
5. Learning Track shows dropdown (filtered to Week 1 plans)
6. Select "AI/ML Bootcamp"
7. Click "Save"
8. Verify mapping updated in table
```

### Workflow 3: Manage Districts
```
1. Go to District Management
2. See all districts with batch counts
3. "Visakhapatnam" has no batches
4. Click "Delete District"
5. Confirm deletion
6. District removed from grid
7. No longer appears in Curriculum Mapping dropdown
```

---

## Testing Checklist

### Curriculum Mapping Page
- [ ] District dropdown shows all districts from `/districts` API
- [ ] "+ New District" button opens form
- [ ] Can create new district and see it in dropdown
- [ ] Can create mapping successfully
- [ ] Edit button appears on each mapping
- [ ] Click Edit → Dropdown appears
- [ ] Dropdown filtered to correct week
- [ ] Can select different plan
- [ ] Save button updates mapping
- [ ] Cancel button discards changes
- [ ] Delete button removes mapping
- [ ] Success/error messages display

### District Admin Page
- [ ] Districts load from `/districts` API
- [ ] All districts shown in grid
- [ ] Active districts show batch count
- [ ] Inactive districts show delete button
- [ ] "+ Add New District" button visible
- [ ] Can create new district from this page
- [ ] Delete button → Confirmation dialog
- [ ] Can confirm/cancel deletion
- [ ] Districts with batches → Delete disabled
- [ ] Success messages show

### Error Scenarios
- [ ] Try to delete district with batches → Error shown
- [ ] Try to create duplicate district → Error shown
- [ ] Try to update with invalid plan → Error shown
- [ ] Network failure → Error shown with retry
- [ ] All errors displayed clearly to user

---

## Files Modified

### Frontend
1. `frontend/src/pages/admin/DistrictMapping.jsx`
   - Added edit mode for mappings
   - Added updateMapping function
   - Added startEdit/cancelEdit functions
   - Districts from API instead of batches
   - Learning track selection with week filtering

2. `frontend/src/pages/admin/DistrictAdmin.jsx`
   - Complete rewrite to fetch districts from API
   - Added delete functionality
   - Added confirmation dialog
   - Updated grid to show all districts
   - Proper error handling

### Backend
1. `backend/app/api/v2.py`
   - Added `PATCH /district-plan-mapping/{mapping_id}` endpoint
   - Validates plan week number
   - Returns updated mapping
   - Proper error handling

---

## Production Readiness

- ✅ No hardcoded values
- ✅ Real database operations
- ✅ Proper error handling
- ✅ User confirmation for destructive operations
- ✅ Validation at API level
- ✅ Success/error messaging
- ✅ Responsive UI
- ✅ Accessibility considerations

---

## Summary of Capabilities

| Feature | Before | After |
|---------|--------|-------|
| District Selection | Only existing districts | All districts from table |
| Learning Track | Static display only | Fully editable |
| Update Mappings | Required delete + recreate | Direct edit with Save |
| Delete Districts | Not possible | Available with confirmation |
| Error Handling | Basic alerts | User-friendly messages |
| Data Source | Implicit from batches | Explicit from API |

---

**Implementation Date**: April 26, 2026
**Status**: ✅ READY FOR TESTING
