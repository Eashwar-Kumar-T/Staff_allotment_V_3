"""
Staff Allocation Module
Contains core allocation algorithms and exclusion logic for the Staff Allotment System
"""

import json
import os
import random
from typing import List, Dict, Set, Tuple, Optional

from config import DB_FILES


def _load_squad_exclusions(date: Optional[str] = None) -> Set[Tuple[str, str]]:
    """
    Return a set of (name_lower, dept_lower) for staff assigned to squad duty or subject handlers.
    Supports either data/squad_allotment.json (date-mapped) or data/squad_members.json (flat list).
    Also loads Subject Handler staff from data/subject_handlers.json.
    If 'date' is provided and the file is date-mapped, only that date is considered; otherwise union of all.
    Ensures files exist; empty files yield empty set.

    Args:
        date: Optional date string (YYYY-MM-DD) to filter squad members for a specific date

    Returns:
        Set of tuples (staff_name_lower, staff_dept_lower) representing excluded staff
    """
    try:
        candidates = [os.path.join('data', 'squad_allotment.json'), os.path.join('data', 'squad_members.json')]
        excluded = set()

        def _pair(item):
            """Convert item to (name_lower, dept_lower) tuple"""
            if isinstance(item, dict):
                return (
                    str(item.get('staff_name', '')).strip().lower(),
                    str(item.get('staff_dept', '')).strip().lower(),
                )
            return (str(item).strip().lower(), '')

        for path in candidates:
            # Create the file if it doesn't exist
            if not os.path.exists(path):
                try:
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    with open(path, 'w') as f:
                        json.dump([], f)
                except Exception:
                    continue

            # Read file
            try:
                with open(path, 'r') as f:
                    data = json.load(f)
            except Exception:
                data = []

            # Parse
            if isinstance(data, dict):
                # date -> list mapping
                if date and date in data:
                    items = data.get(date, [])
                    if isinstance(items, list):
                        for it in items:
                            excluded.add(_pair(it))
                else:
                    for items in data.values():
                        if isinstance(items, list):
                            for it in items:
                                excluded.add(_pair(it))
            elif isinstance(data, list):
                for it in data:
                    excluded.add(_pair(it))

        # NOTE: Subject handler staff exclusions are handled separately by
        # load_subject_handler_exclusions(), which correctly checks whether each
        # subject has halls assigned before excluding those staff.
        # Do NOT load subject_handlers.json here to avoid excluding handlers
        # when their subject has no halls configured for this exam.

        return excluded
    except Exception:
        return set()


def load_subject_handler_exclusions(date: Optional[str] = None) -> Set[str]:
    """
    Load staff assigned as Subject Handlers for subjects with halls on the given date.
    Only excludes Subject Handlers who are actually assigned to subjects with halls for this specific date.

    Args:
        date: The allocation date to check for (format: YYYY-MM-DD)

    Returns:
        Set of staff names (lowercase) that should be excluded from general allotment.
    """
    excluded_staff = set()

    try:
        # Load subject handlers data
        if not os.path.exists(DB_FILES['subject_handlers']):
            print("Subject Handler Exclusions: No subject_handlers.json file found")
            return excluded_staff

        with open(DB_FILES['subject_handlers'], 'r') as f:
            subject_handlers = json.load(f)

        # Load subject classes to check which subjects have halls assigned
        subject_classes = {}
        if os.path.exists(DB_FILES['subject_classes']):
            try:
                with open(DB_FILES['subject_classes'], 'r') as f:
                    subject_classes = json.load(f)
            except Exception as e:
                print(f"Subject Handler Exclusions: Error loading subject_classes.json - {e}")

        print(f"Subject Handler Exclusions: Checking {len(subject_handlers)} subjects for date {date}")
        print(f"Subject Handler Exclusions: Found {len(subject_classes)} subjects with hall assignments")

        # Only exclude staff from subjects that have halls assigned
        subjects_with_staff_excluded = []

        for subject_code, subject_data in subject_handlers.items():
            # Check if this subject has halls assigned in subject_classes.json
            subject_has_halls = False
            if subject_code in subject_classes:
                halls = subject_classes[subject_code]
                # subject_classes.json structure: {"SUBJECT_CODE": ["Hall1", "Hall2"]}
                if isinstance(halls, list) and len(halls) > 0:
                    subject_has_halls = True
                    print(f"Subject Handler Exclusions: {subject_code} has {len(halls)} halls: {halls}")
                else:
                    print(f"Subject Handler Exclusions: {subject_code} has no halls (empty or invalid)")
            else:
                print(f"Subject Handler Exclusions: {subject_code} not found in subject_classes.json")

            if not subject_has_halls:
                print(f"Subject Handler Exclusions: Skipping {subject_code} - no halls assigned")
                continue

            # This subject has halls, so exclude its staff from general allotment
            staff_excluded_for_subject = []

            # Handle the actual structure: {"SUBJECT_CODE": [{"name": "Name1", "dept": "Dept1"}]}
            if isinstance(subject_data, list):
                for staff_item in subject_data:
                    if isinstance(staff_item, dict):
                        name = staff_item.get('name', '').strip()
                        if name:
                            excluded_staff.add(name.lower())
                            staff_excluded_for_subject.append(name)
            elif isinstance(subject_data, dict) and 'staff' in subject_data:
                # Handle new structure if it exists: {"SUBJECT_CODE": {"halls": [...], "staff": ["Name1", ...]}}
                staff_names = subject_data.get('staff', [])
                for name in staff_names:
                    if isinstance(name, str) and name.strip():
                        excluded_staff.add(name.strip().lower())
                        staff_excluded_for_subject.append(name.strip())

            if staff_excluded_for_subject:
                subjects_with_staff_excluded.append({
                    'subject': subject_code,
                    'staff': staff_excluded_for_subject
                })
                print(f"Subject Handler Exclusions: Excluding staff from {subject_code}: {staff_excluded_for_subject}")

        print(f"Subject Handler Exclusions: Found {len(excluded_staff)} staff to exclude from general allotment")

        if subjects_with_staff_excluded:
            print("Subject Handler Exclusions: Staff excluded by subject:")
            for subject_info in subjects_with_staff_excluded:
                staff_list = ", ".join(subject_info['staff'])
                print(f"  - {subject_info['subject']}: {staff_list}")
        else:
            print("Subject Handler Exclusions: No staff excluded (no subjects with halls have assigned staff)")

    except Exception as e:
        print(f"Subject Handler Exclusions: Error loading subject handlers - {e}")
        excluded_staff = set()

    return excluded_staff


def allocate_staff(staff_list: List[Dict], classes_list: List[Dict], date: str) -> List[Dict]:
    """
    Allocate staff to classes based on room modifiers:
    - No modifiers: Two staff members (any gender)
    - Girls Only: Two female staff members
    - Single Staff: One staff member (any gender)
    - Both modifiers (Girls Only + Single Staff): One female staff member

    Args:
        staff_list: List of staff dictionaries with keys: staff_name, staff_dept, staff_gender
        classes_list: List of class/room dictionaries with keys: room_no, girls_only, single_staff
        date: The allocation date (format: YYYY-MM-DD)

    Returns:
        List of allotment dictionaries with keys: room_no, staff (list of staff dicts)

    Raises:
        Exception: If there's an error during allocation
    """
    try:
        initial_staff_count = len(staff_list)
        print(f"\n=== STAFF ALLOCATION FOR {date} ===")
        print(f"Starting with {initial_staff_count} total staff members")

        # STEP 1: Load Subject Handler exclusions using dedicated method (date-aware)
        subject_handler_exclusions = load_subject_handler_exclusions(date)

        # STEP 2: Load Squad exclusions (squad_allotment.json, squad_members.json)
        squad_exclusions = set()
        try:
            squad_pairs = _load_squad_exclusions(date)
            # Extract just the names from squad pairs for easier comparison
            for name_lower, dept_lower in squad_pairs:
                squad_exclusions.add(name_lower)
            print(f"Squad Exclusions: Found {len(squad_exclusions)} squad staff to exclude")
            if squad_exclusions:
                print(f"Excluded Squad staff: {sorted(list(squad_exclusions))}")
        except Exception as e:
            print(f"Error loading squad exclusions: {e}")

        # STEP 3: Load manually excluded staff
        manually_excluded = set()
        excluded_staff_file = os.path.join('data', 'excluded_staff.json')
        if os.path.exists(excluded_staff_file):
            try:
                with open(excluded_staff_file, 'r') as f:
                    excluded_list = json.load(f)
                    manually_excluded = {name.strip().lower() for name in excluded_list if isinstance(name, str)}
                print(f"Manual Exclusions: Found {len(manually_excluded)} manually excluded staff")
                if manually_excluded:
                    print(f"Excluded Manual staff: {sorted(list(manually_excluded))}")
            except Exception as e:
                print(f"Error loading manually excluded staff: {e}")

        # STEP 4: Combine all exclusions
        all_excluded_names = subject_handler_exclusions.union(squad_exclusions).union(manually_excluded)
        print(f"\nTOTAL EXCLUSIONS: {len(all_excluded_names)} staff will be excluded from general allotment")

        # STEP 5: Filter staff list - exclude all staff in the combined exclusion set
        filtered_staff = []
        excluded_staff_details = []

        for staff in staff_list:
            staff_name = staff.get('staff_name', '').strip()
            staff_name_lower = staff_name.lower()

            if staff_name_lower in all_excluded_names:
                # This staff member is excluded
                exclusion_reasons = []
                if staff_name_lower in subject_handler_exclusions:
                    exclusion_reasons.append("Subject Handler")
                if staff_name_lower in squad_exclusions:
                    exclusion_reasons.append("Squad Member")
                if staff_name_lower in manually_excluded:
                    exclusion_reasons.append("Manually Excluded")

                excluded_staff_details.append({
                    'name': staff_name,
                    'dept': staff.get('staff_dept', ''),
                    'reasons': exclusion_reasons
                })
            else:
                # This staff member is available for general allotment
                filtered_staff.append(staff)

        # Update staff_list to the filtered version
        staff_list = filtered_staff

        # STEP 6: Report exclusion results
        final_staff_count = len(staff_list)
        excluded_count = initial_staff_count - final_staff_count

        print(f"\nEXCLUSION RESULTS:")
        print(f"- Available for general allotment: {final_staff_count} staff")
        print(f"- Excluded from general allotment: {excluded_count} staff")

        if excluded_staff_details:
            print(f"\nDETAILED EXCLUSIONS:")
            for staff_detail in excluded_staff_details:
                reasons = ", ".join(staff_detail['reasons'])
                print(f"- {staff_detail['name']} ({staff_detail['dept']}) - {reasons}")

        print(f"=== PROCEEDING WITH ALLOCATION ===\n")

        # NOTE: Subject handler rooms are NOT removed from classes_list.
        # Each hall in subject_classes.json still receives regular invigilators
        # through the general allotment. The subject handlers (who cover their
        # specific subject duties in those halls) are already excluded from the
        # general staff pool via load_subject_handler_exclusions() above.
        # Subjects with no handler assigned are simply skipped in the subject
        # handlers PDF section (guarded by "if not staff_entries: continue").

        # Randomize staff list to ensure fair distribution
        random.shuffle(staff_list)

        # Initialize allotments list
        allotments = []

        # Process each room
        for class_info in classes_list:
            room_no = class_info['room_no']
            girls_only = class_info['girls_only']
            single_staff = class_info['single_staff']

            # Filter eligible staff based on room requirements
            eligible_staff = []
            if girls_only:
                eligible_staff = [s for s in staff_list if s.get('staff_gender', '').upper() in ['F', 'FEMALE']]
            else:
                eligible_staff = staff_list.copy()

            # Determine number of staff needed
            staff_needed = 1 if single_staff else 2

            # Select required number of staff
            selected_staff = []
            while len(selected_staff) < staff_needed and eligible_staff:
                staff = eligible_staff.pop(0)
                selected_staff.append(staff)
                staff_list.remove(staff)  # Remove from main available pool

            # Add to allotments if staff was assigned
            if selected_staff:
                allotments.append({
                    'room_no': room_no,
                    'staff': selected_staff
                })

        return allotments

    except Exception as e:
        print(f"Error in allocate_staff: {str(e)}")
        import traceback
        print(f"Error details: {traceback.format_exc()}")
        raise


def allocate_staff_dept_wise(staff_list: List[Dict], classes_list: List[Dict], date: str) -> List[Dict]:
    """
    Strict department-wise staff allocation.

    Rules:
    - Each dept's staff is ONLY assigned to rooms mapped to that dept.
    - Squad members (squad_members.json) are never used in allotments.
    - Subject handlers and manually excluded staff are also excluded.
    - Unmapped rooms are skipped entirely.
    - Excess staff after a dept's rooms are filled are left free.
    - Empty rooms (dept had fewer staff than rooms) appear in result with staff=[].

    Allocation per dept (even distribution):
      s staff, r rooms →
        if s >= 2r : every room gets 2 staff
        if r ≤ s < 2r: (s-r) rooms get 2, (2r-s) rooms get 1
        if 0 < s < r : s rooms get 1, (r-s) rooms get 0 (empty)
        if s = 0    : all rooms empty

    Falls back to allocate_staff() if dept_hall_mapping.json is missing/empty.
    """
    import traceback as _tb
    from collections import defaultdict

    def _is_female(s: Dict) -> bool:
        return s.get('staff_gender', '').strip().upper() in ('F', 'FEMALE')

    def _distribute(pool: List[Dict], rooms: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Even distribution of pool across rooms.
        girls_only rooms are served from the female sub-pool first.
        single_staff rooms get at most 1.
        Returns {room_no: [staff, ...]}.
        """
        result: Dict[str, List[Dict]] = {}
        used: Set[str] = set()

        female_pool = [s for s in pool if _is_female(s)]
        all_pool    = list(pool)

        # ── Girls-only rooms (use female pool only) ───────────────────────
        girls_rooms  = [r for r in rooms if r.get('girls_only')]
        other_rooms  = [r for r in rooms if not r.get('girls_only')]
        random.shuffle(girls_rooms)

        # Separate girls_only into single vs normal
        girls_single = [r for r in girls_rooms if r.get('single_staff')]
        girls_normal = [r for r in girls_rooms if not r.get('single_staff')]

        gf = [s for s in female_pool]  # female pool for girls rooms
        random.shuffle(gf)

        def _take(src_pool, cap):
            taken = [s for s in src_pool if s.get('staff_name') not in used][:cap]
            for s in taken:
                used.add(s.get('staff_name'))
            return taken

        for room in girls_single:
            result[room['room_no']] = _take(gf, 1)
        for room in girls_normal:
            result[room['room_no']] = _take(gf, 2)

        # ── Other (mixed-gender) rooms ────────────────────────────────────
        single_rooms = [r for r in other_rooms if r.get('single_staff')]
        normal_rooms = [r for r in other_rooms if not r.get('single_staff')]
        random.shuffle(single_rooms)
        random.shuffle(normal_rooms)

        mixed = [s for s in all_pool if s.get('staff_name') not in used]
        random.shuffle(mixed)

        # Single-staff rooms: 1 each
        for room in single_rooms:
            result[room['room_no']] = _take(mixed, 1)

        # Normal rooms: even distribution
        remaining = [s for s in mixed if s.get('staff_name') not in used]
        s_count = len(remaining)
        r_count = len(normal_rooms)

        if r_count == 0:
            pass
        elif s_count == 0:
            for room in normal_rooms:
                result[room['room_no']] = []
        elif s_count >= 2 * r_count:
            counts = [2] * r_count
        elif s_count >= r_count:
            rooms_with_2 = s_count - r_count
            counts = [2] * rooms_with_2 + [1] * (r_count - rooms_with_2)
        else:
            counts = [1] * s_count + [0] * (r_count - s_count)

        if r_count > 0 and s_count > 0:
            idx = 0
            for i, room in enumerate(normal_rooms):
                cnt = counts[i]
                result[room['room_no']] = remaining[idx: idx + cnt]
                idx += cnt

        # Fill any room not yet in result with []
        for room in rooms:
            result.setdefault(room['room_no'], [])

        return result

    try:
        print(f"\n=== DEPT-WISE ALLOCATION FOR {date} ===")
        print(f"Starting with {len(staff_list)} staff members")

        # ── 1. Build exclusion set ────────────────────────────────────────────
        subject_handler_exclusions = load_subject_handler_exclusions(date)

        # All squad members (not just those on duty) — never used in allotments
        squad_exclusions: Set[str] = set()
        try:
            with open(DB_FILES['squad_members'], 'r') as _f:
                _raw = json.load(_f)
            for entry in _raw:
                if isinstance(entry, dict):
                    squad_exclusions.add(entry.get('staff_name', '').strip().lower())
                else:
                    squad_exclusions.add(str(entry).strip().lower())
            print(f"Squad exclusions: {len(squad_exclusions)}")
        except Exception as _e:
            print(f"Could not load squad members: {_e}")

        manually_excluded: Set[str] = set()
        excluded_file = os.path.join('data', 'excluded_staff.json')
        if os.path.exists(excluded_file):
            try:
                with open(excluded_file, 'r') as f:
                    manually_excluded = {n.strip().lower() for n in json.load(f)
                                         if isinstance(n, str)}
                print(f"Manual exclusions: {len(manually_excluded)}")
            except Exception as e:
                print(f"Error loading manual exclusions: {e}")

        all_excluded = subject_handler_exclusions | squad_exclusions | manually_excluded
        filtered_staff = [s for s in staff_list
                          if s.get('staff_name', '').strip().lower() not in all_excluded]
        print(f"After exclusions: {len(filtered_staff)} staff available")

        # ── 2. Load dept → rooms mapping ──────────────────────────────────────
        mapping: Dict[str, List[str]] = {}
        try:
            with open(DB_FILES['dept_hall_mapping'], 'r') as f:
                raw_map = json.load(f)
            if isinstance(raw_map, dict):
                mapping = {k: v for k, v in raw_map.items() if isinstance(v, list) and v}
        except Exception:
            pass

        if not mapping:
            print("No dept_hall_mapping found — falling back to random allocation")
            return allocate_staff(filtered_staff, classes_list, date)

        # ── 3. Build room → dept lookup ───────────────────────────────────────
        room_to_dept: Dict[str, str] = {}
        for dept, rooms in mapping.items():
            for room in rooms:
                room_to_dept[room] = dept

        print(f"Room→dept map: {len(room_to_dept)} rooms across "
              f"{len(set(room_to_dept.values()))} depts")

        # ── 4. Partition classes_list into dept buckets (skip unmapped) ───────
        dept_rooms: Dict[str, List[Dict]] = defaultdict(list)
        skipped = 0
        for room_info in classes_list:
            dept = room_to_dept.get(room_info['room_no'])
            if dept:
                dept_rooms[dept].append(room_info)
            else:
                skipped += 1
        if skipped:
            print(f"Skipped {skipped} unmapped rooms")

        # ── 5. Allocate per dept ──────────────────────────────────────────────
        results: Dict[str, List[Dict]] = {}

        for dept, rooms in dept_rooms.items():
            dept_staff = [s for s in filtered_staff
                          if s.get('staff_dept', '').strip() == dept]
            random.shuffle(dept_staff)
            random.shuffle(rooms)
            dept_result = _distribute(dept_staff, rooms)
            results.update(dept_result)
            assigned_count = sum(len(v) for v in dept_result.values())
            print(f"  {dept}: {len(dept_staff)} staff → {len(rooms)} rooms "
                  f"({assigned_count} assigned, {len(dept_staff) - assigned_count} free)")

        # ── 6. Build return list (include empty rooms so PDF can render them) ─
        allotments = [{'room_no': rno, 'staff': staff}
                      for rno, staff in results.items()]

        print(f"=== DEPT-WISE COMPLETE: {len(allotments)} rooms "
              f"({sum(1 for a in allotments if a['staff'])} with staff, "
              f"{sum(1 for a in allotments if not a['staff'])} empty) ===\n")
        return allotments

    except Exception as e:
        print(f"Error in allocate_staff_dept_wise: {e}")
        print(_tb.format_exc())
        raise
