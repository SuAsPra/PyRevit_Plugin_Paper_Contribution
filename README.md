# Green BIM Analyzer for Revit

A Python-based **pyRevit plugin** that evaluates the sustainability characteristics of an Autodesk Revit model and generates an automated **Green BIM Scorecard**.

The plugin extracts architectural, structural, MEP, transportation, and environmental information directly from a Revit project and computes several sustainability indicators such as green cover, roof reflectance (SRI), pedestrian capacity, parking availability, lighting quality, and more.

---

## Features

### Architectural Analysis
- Door count
- Window count
- Wall count
- Floor count
- Roof count

### Structural Analysis
- Beam count
- Column count

### MEP Analysis
- Plumbing fixtures
- Pipe network
- Mechanical equipment
- Lighting fixtures
- Electrical equipment

### Site Analysis
- Site area
- Green cover estimation
- Plant count
- Parking space estimation
- Pedestrian path detection
- Pedestrian capacity estimation
- Elevator detection

### Sustainability Metrics
- Roof Solar Reflectance Index (SRI)
- Green cover percentage
- Lighting Lux estimation
- Sustainability score (0–60)

### Final Report
Displays a complete Green BIM report inside Revit using a pyRevit dialog.

---

## Technologies Used

- Python
- pyRevit
- Autodesk Revit API

---

# Installation

## 1. Requirements

Install:

- Autodesk Revit (2022 or later recommended)
- pyRevit

Download pyRevit from:

https://github.com/pyrevitlabs/pyRevit

---

## 2. Clone the repository

```bash
git clone https://github.com/yourusername/GreenBIMAnalyzer.git
```

---

## 3. Locate pyRevit Extensions Folder

Open Windows Explorer and navigate to:

```
%APPDATA%\pyRevit\Extensions
```

Example:

```
C:\Users\<username>\AppData\Roaming\pyRevit\Extensions
```

---

## 4. Copy the Extension

Copy the project folder into the Extensions directory.

Example:

```
GreenBIM.extension
```

Result:

```
Extensions
│
└── GreenBIM.extension
```

---

## 5. Folder Structure

pyRevit-Master\extensions\GreenBIM.extension\GreenBIM.tab\Main.panel\ScoreGenerator.pushbutton

---

## 6. bundle.yaml

Inside every pushbutton folder create a file named

```
bundle.yaml
```

Example:

```yaml
title: Green BIM Analyzer

tooltip: |
  Generates an automated Green BIM sustainability report.

author: Your Name
```

This file tells pyRevit how the command should appear in the ribbon.

---

## 7. extension.json

Place this file in the root of the extension.

Example

```json
{
  "name": "GreenBIM",
  "author": "Your Name"
}
```

---

## 8. Reload pyRevit

Inside Revit:

```
pyRevit
→ Reload
```

The new ribbon tab should now appear.

---

# How It Works

The plugin scans the active Revit model and collects information using the Autodesk Revit API.

It then calculates:

- Building element counts
- Parking capacity
- Roof Solar Reflectance Index (SRI)
- Site green cover
- Pedestrian infrastructure
- Lighting performance
- Sustainability score

Finally, it displays a summarized Green BIM Scorecard.

---

# Output

Example report

```
GREEN BIM REPORT

Architectural
--------------
Doors
Windows
Walls
Levels
Roofs

Structural
--------------
Beams
Columns

MEP
--------------
Mechanical Equipment
Lighting
Electrical
Plumbing

Site
--------------
Parking
Elevators
Pedestrian Paths

Sustainability
--------------
Average Roof SRI
Green Cover
Average Lux

Overall Score
--------------
xx / 60
```

---

# Future Improvements

- Export report to PDF
- Export report to Excel
- LEED score estimation
- IGBC compliance checks
- Energy consumption analysis
- Carbon footprint estimation
- Interactive dashboard
- Automatic recommendations for improving sustainability

---

# License

MIT License

---

# Author

Paper not published yet. Developed using Python and the Autodesk Revit API with pyRevit.
