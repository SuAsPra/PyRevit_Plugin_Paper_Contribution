from Autodesk.Revit.DB import *
from pyrevit import revit, forms

doc = revit.doc


# -----------------------------
# SAFE PARAMETER VALUE
# -----------------------------
def get_param_value(p):
    try:
        if p.StorageType == StorageType.Double:
            return p.AsDouble()
        elif p.StorageType == StorageType.Integer:
            return p.AsInteger()
        elif p.StorageType == StorageType.String:
            return p.AsString()
    except:
        return None


# -----------------------------
# FUNCTION TO COUNT ELEMENTS
# -----------------------------
def count_elements(category):
    elements = FilteredElementCollector(doc)\
        .OfCategory(category)\
        .WhereElementIsNotElementType()\
        .ToElements()
    return len(elements)


# -----------------------------
# DATA COLLECTION
# -----------------------------

door_count = count_elements(BuiltInCategory.OST_Doors)
window_count = count_elements(BuiltInCategory.OST_Windows)
wall_count = count_elements(BuiltInCategory.OST_Walls)

# Fixed floors by taking levels
levels = FilteredElementCollector(doc)\
    .OfCategory(BuiltInCategory.OST_Levels)\
    .WhereElementIsNotElementType()\
    .ToElements()

floor_count = len(levels)
roof_count = count_elements(BuiltInCategory.OST_Roofs)

beam_count = count_elements(BuiltInCategory.OST_StructuralFraming)
column_count = count_elements(BuiltInCategory.OST_StructuralColumns)

plumbing_count = count_elements(BuiltInCategory.OST_PlumbingFixtures)
pipe_count = count_elements(BuiltInCategory.OST_PipeCurves)

mechanical_count = count_elements(BuiltInCategory.OST_MechanicalEquipment)

lighting_count = count_elements(BuiltInCategory.OST_LightingFixtures)
electrical_count = count_elements(BuiltInCategory.OST_ElectricalEquipment)

plant_count = count_elements(BuiltInCategory.OST_Planting)


# -----------------------------
# PARKING SPACES COUNT + AREA
# 1 parking component (from Masses & Site) = 6 bays
# Each bay = 2.5m x 5m = 12.5 sqm (standard size)
# -----------------------------

BAYS_PER_COMPONENT = 6
AREA_PER_BAY = 12.5   # sqm (2.5m x 5m standard bay)

parking_elements = FilteredElementCollector(doc)\
    .OfCategory(BuiltInCategory.OST_Parking)\
    .WhereElementIsNotElementType()\
    .ToElements()

parking_component_count = len(parking_elements)
parking_space_count = parking_component_count * BAYS_PER_COMPONENT
total_parking_area = parking_space_count * AREA_PER_BAY

print("Parking components found:", parking_component_count)
print("Total parking spaces (bays):", parking_space_count)
print("Total parking area: {} sqm".format(total_parking_area))


# -----------------------------
# ELEVATOR COUNT
# Searches SpecialityEquipment, GenericModel, MechanicalEquipment
# Matches: Elevator-Electric, Elevator-Hydraulic, Lift, etc.
# -----------------------------

ELEVATOR_KEYWORDS = [
    "elevator",
    "lift",
    "escalator"
]

# -----------------------------
# ELEVATOR COUNT (FINAL FIX)
# -----------------------------

# -----------------------------
# ELEVATOR COUNT (COMPATIBLE FIX)
# -----------------------------

# -----------------------------
# ELEVATOR COUNT (PRECISE MATCH)
# -----------------------------

elevator_count = 0
elevator_names_found = []
seen_ids = set()

TARGET_FAMILIES = [
    "elevator-electric",
    "elevator-hydraulic"
]

collector = FilteredElementCollector(doc)\
    .WhereElementIsNotElementType()\
    .ToElements()

for elem in collector:
    try:
        if elem.Id in seen_ids:
            continue

        family = ""
        name = ""

        # Get family safely
        try:
            if hasattr(elem, "Symbol") and elem.Symbol:
                if elem.Symbol.Family:
                    family = elem.Symbol.Family.Name.lower()
        except:
            pass

        try:
            name = (elem.Name or "").lower()
        except:
            pass

        combined = family + " " + name

        # EXACT MATCH ONLY
        if any(target in combined for target in TARGET_FAMILIES):
            elevator_count += 1
            elevator_names_found.append("{} | {}".format(family, name))
            seen_ids.add(elem.Id)

    except:
        pass
elevator_count = (elevator_count-1)/2 # Adjusting for double counting
print("Elevators found:", elevator_count) 
for e in elevator_names_found:
    print("  -", e)

# -----------------------------
# ROOF SRI (AREA WEIGHTED)
# -----------------------------

total_area = 0
weighted_sri_sum = 0

roofs = FilteredElementCollector(doc)\
    .OfCategory(BuiltInCategory.OST_Roofs)\
    .WhereElementIsNotElementType()\
    .ToElements()

for roof in roofs:
    area_param = roof.LookupParameter("Area")
    if area_param:
        area = area_param.AsDouble() * 0.0929
    else:
        area = 0

    type_id = roof.GetTypeId()
    if not type_id or type_id == ElementId.InvalidElementId:
        continue

    roof_type = doc.GetElement(type_id)
    absorptance = None

    for p in roof_type.Parameters:
        try:
            pname = p.Definition.Name.lower()
            if "absorptance" in pname:
                val = p.AsDouble()
                if val is not None:
                    absorptance = val
        except:
            pass

    if absorptance is not None and area > 0:
        reflectance = 1 - absorptance
        sri = reflectance * 100
        weighted_sri_sum += sri * area
        total_area += area

avg_sri = 0
if total_area > 0:
    avg_sri = weighted_sri_sum / total_area


# -----------------------------
# SITE AREA (TopoSolid)
# -----------------------------

site_area = 0

topos = FilteredElementCollector(doc)\
    .OfCategory(BuiltInCategory.OST_Toposolid)\
    .WhereElementIsNotElementType()\
    .ToElements()

for topo in topos:
    area_param = topo.LookupParameter("Area")
    if area_param:
        site_area += area_param.AsDouble() * 0.0929

print("TopoSolid Count:", len(topos))
print("Site Area: {} sqm".format(site_area))


# -----------------------------
# GREEN COVER CALCULATION
# Each plant assumed 10 sqm coverage
# -----------------------------

plants = FilteredElementCollector(doc)\
    .OfCategory(BuiltInCategory.OST_Planting)\
    .WhereElementIsNotElementType()\
    .ToElements()

plant_count = len(plants)

AREA_PER_PLANT = 10   # sqm per plant
green_area = plant_count * AREA_PER_PLANT

green_cover_percent = 0
print("Green Area: {} sqm".format(green_area))

if site_area > 0:
    green_cover_percent = min((float(green_area) / site_area) * 100, 100)


# -----------------------------
# PEDESTRIAN PATH (ULTIMATE FIX)
# -----------------------------

path_count = 0
total_path_area = 0

topos = FilteredElementCollector(doc)\
    .OfCategory(BuiltInCategory.OST_Toposolid)\
    .WhereElementIsNotElementType()\
    .ToElements()

for topo in topos:
    try:
        type_name = ""

        #  METHOD 1: Get Type Element Name (MOST RELIABLE)
        type_id = topo.GetTypeId()
        if type_id and type_id != ElementId.InvalidElementId:
            topo_type = doc.GetElement(type_id)
            if topo_type:
                type_name = (topo_type.get_Parameter(BuiltInParameter.SYMBOL_NAME_PARAM).AsString() or "").lower()

        #  METHOD 2 (fallback)
        if not type_name:
            p = topo.get_Parameter(BuiltInParameter.ELEM_TYPE_PARAM)
            if p:
                type_name = (p.AsValueString() or "").lower()

        #  DEBUG PRINT
        print("Detected Type:", type_name)

        #  PATH DETECTION
        if "path" in type_name:
            path_count += 1

            area_param = topo.LookupParameter("Area")
            if area_param:
                area = area_param.AsDouble() * 0.0929
                total_path_area += area

    except Exception as e:
        print("Error:", e)


print("Path Count:", path_count)
print("Total Path Area:", round(total_path_area, 2), "sqm")

# -----------------------------
# PEDESTRIAN CAPACITY (OPTIONAL)
# -----------------------------

AREA_PER_PERSON = 1.5  # sqm per person (comfortable walking)

pedestrian_capacity = 0

if total_path_area > 0:
    pedestrian_capacity = total_path_area / AREA_PER_PERSON

print("Estimated Pedestrian Capacity:", int(pedestrian_capacity), "people")

# -----------------------------
# LIGHTING LUX ESTIMATION
# -----------------------------

total_lumens = 0

lights = FilteredElementCollector(doc)\
    .OfCategory(BuiltInCategory.OST_LightingFixtures)\
    .WhereElementIsNotElementType()\
    .ToElements()

for light in lights:
    lumens = None
    type_id = light.GetTypeId()

    if type_id and type_id != ElementId.InvalidElementId:
        light_type = doc.GetElement(type_id)

        if light_type:
            for p in light_type.Parameters:
                try:
                    pname = p.Definition.Name.lower()
                    if "lumen" in pname or "intensity" in pname:
                        lumens = p.AsDouble()
                    if lumens is None and "watt" in pname:
                        watts = p.AsDouble()
                        lumens = watts * 100
                except:
                    pass

    if lumens:
        total_lumens += lumens

print("Total lights found:", len(lights))


# -----------------------------
# FLOOR AREA
# -----------------------------

total_floor_area = 0

floors = FilteredElementCollector(doc)\
    .OfCategory(BuiltInCategory.OST_Floors)\
    .WhereElementIsNotElementType()\
    .ToElements()

for f in floors:
    area_param = f.LookupParameter("Area")
    if area_param:
        total_floor_area += area_param.AsDouble() * 0.0929

avg_lux = 0
if total_floor_area > 0:
    avg_lux = total_lumens / total_floor_area


# -----------------------------
# SCORING LOGIC
# -----------------------------

score = 0
report = []

if door_count > 0:
    score += 5
    report.append("Doors present (+5)")
else:
    report.append("No doors found")

if window_count > 0:
    score += 5
    report.append("Windows present (+5)")
else:
    report.append("No windows found")

if plumbing_count > 0:
    score += 10
    report.append("Plumbing fixtures present (+10)")
else:
    report.append("No plumbing fixtures")

if pipe_count > 0:
    score += 5
    report.append("Water pipe network present (+5)")
else:
    report.append("No pipe network detected")

if mechanical_count > 0:
    score += 10
    report.append("Mechanical systems present (+10)")
else:
    report.append("No mechanical systems detected")

if plant_count > 0:
    score += 15
    report.append("Greenery present (+15)")
else:
    report.append("No greenery found")

if lighting_count > 0:
    score += 5
    report.append("Lighting systems present (+5)")
else:
    report.append("No lighting systems found")

if electrical_count > 0:
    score += 5
    report.append("Electrical systems present (+5)")
else:
    report.append("No electrical systems found")

# SRI scoring
if avg_sri >= 64:
    score += 5
    report.append("High SRI roof materials detected (+5)")
elif avg_sri >= 29:
    score += 3
    report.append("Moderate SRI roof materials detected (+3)")
else:
    report.append("Low SRI roof materials")

# Green cover scoring
if green_cover_percent >= 35:
    score += 5
    report.append("High green cover (>35%) (+5)")
elif green_cover_percent >= 20:
    score += 3
    report.append("Moderate green cover (+3)")
else:
    report.append("Low green cover")

# Lighting quality scoring
if avg_lux >= 300:
    score += 5
    report.append("Good lighting levels (>300 lux) (+5)")
elif avg_lux >= 150:
    score += 3
    report.append("Moderate lighting levels (+3)")
else:
    report.append("Low lighting levels")


# -----------------------------
# FINAL REPORT (UPDATED)
# -----------------------------

final_message = (
    "GREEN BIM REPORT\n\n"

    "--- ARCHITECTURAL ---\n"
    "Doors: {}\n"
    "Windows: {}\n"
    "Walls: {}\n"
    "Floors (Levels): {}\n"
    "Roofs: {}\n\n"

    "--- STRUCTURAL ---\n"
    "Beams: {}\n"
    "Columns: {}\n\n"

    "--- MEP ---\n"
    "Plumbing Fixtures: {}\n"
    "Pipes: {}\n"
    "Mechanical Equipment: {}\n"
    "Lighting Fixtures: {}\n"
    "Electrical Equipment: {}\n\n"

    "--- SITE & TRANSPORT ---\n"
    "Plants: {}\n"
    "Parking Components: {}\n"
    "Parking Spaces: {}\n"
    "Total Parking Area: {} sqm\n"
    "Elevators: {}\n"
    "\n"
    "Pedestrian Paths: {}\n"
    "Total Path Area: {} sqm\n"
    "Pedestrian Capacity: {}\n\n"

    "--- SUSTAINABILITY ---\n"
    "Average Roof SRI: {}\n"
    "Green Cover: {} %\n"
    "Average Lux: {}\n\n"

    "SCORE: {} / 60\n\n"

    "--- BREAKDOWN ---\n"
    "{}"
).format(
    door_count,
    window_count,
    wall_count,
    floor_count,
    roof_count,
    beam_count,
    column_count,
    plumbing_count,
    pipe_count,
    mechanical_count,
    lighting_count,
    electrical_count,

    plant_count,
    parking_component_count,
    parking_space_count,
    round(total_parking_area, 2),

    int(elevator_count),
    path_count,
    round(total_path_area, 2),
    int(pedestrian_capacity),

    round(avg_sri, 2),
    round(green_cover_percent, 2),
    round(avg_lux, 2),

    score,
    "\n".join(report)
)

forms.alert(final_message, title="GreenBIM Scorecard")