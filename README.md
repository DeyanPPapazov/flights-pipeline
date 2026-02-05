# Flight Data Analyzer

A specialized basic full-stack web application designed to process, analyze, and visualize aviation log files. This tool is specifically built to identify slot violations based on **CTOT (Calculated Take-Off Time)** vs. **ATOT (Actual Take-Off Time)** windows, specifically focusing on flights within the Bulgarian airspace.

---

##  Features

* **Custom CSV Parsing:** Robust handling of aviation data formats, including header detection and row alignment for specific log structures.
* **Automatic Violation Detection:** **C (Calculated) Windows:** Flags flights departing outside the -5/+10 minute window.
    * **E (Estimated) Windows:** Flags flights departing outside the -15/+15 minute window.
* **Intelligent Date Handling:** Automatically accounts for flights that cross the midnight threshold (24-hour rollover).
* **Real-time Statistics:** Instant calculation of:
    * Total flight counts.
    * Violations from Bulgarian airports (LBxx).
    * FLS (Flight Suspension) messages.
    * Regulated vs. Non-regulated traffic.
* **Dynamic UI:** Interactive filtering by ADEP, ADES, and flight status with immediate table updates and color-coded feedback.

---

## Tech Stack

| Layer       | Technology                               |
|-------------|------------------------------------------|
| **Backend** | Python 3 (Flask)                        |
| **Data** | Pandas (Data Analysis & Manipulation)    |
| **Frontend**| JavaScript, HTML5, CSS3           |
| **API** | RESTful JSON Endpoints                  |

---

## Getting Started

### 1. Prerequisites
* Python 3.8 or higher installed on your machine.

### 2. Installation
Clone the repository and navigate to the project folder:
```bash
git clone https://github.com/DeyanPPapazov/flight-data-analyzer.git
cd flight-data-analyzer
```

### 3. Install dependencies
```bash
pip install flask pandas
```

### 4. Run the app
```bash
python app.py # Or python3 app.py
```

## Data Requirements

The application is designed to parse specific aviation log formats. To ensure the analysis engine works correctly, your CSV file must meet the following criteria:

### 1. Header Structure
The parser scans the file for a specific header line. Your file must contain a line that starts exactly with:
`ENTRY,STA,ARCID...`

### 2. Mandatory Columns
The following columns must be present and correctly named for the filtering and violation logic to function:

| Column Name | Description | Purpose |
| :--- | :--- | :--- |
| **ARCID** | Aircraft Callsign | Identification |
| **ADEP** | Departure Airport | Origin filtering & Bulgaria (LB) detection |
| **ADES** | Destination Airport | Route filtering |
| **MSG** | Message Type | Detects **FLS** (Flight Suspension) |
| **REGUL+** | Regulation Indicator | Identifies if a flight is regulated |
| **E/CTOT** | Estimated/Calculated Time | Used as the "Planned" departure time |
| **A/TTOT** | Actual Take-Off Time | Used as the "Real" departure time |

### 3. Violation Logic (CTOT Windows)
The system automatically calculates the deviation between `E/CTOT` and `A/TTOT`. A flight is marked as **Violated** if it falls outside these specific windows:

* **Type 'C' (Calculated):** Must depart between **-5 and +10 minutes** of the planned time.
* **Type 'E' (Estimated):** Must depart between **-15 and +15 minutes** of the planned time.

## 🖥️ User Interface & UX

The application provides a modern, interactive dashboard designed for high-density aviation data analysis. The interface focuses on readability and rapid identification of operational issues.

### Interactive Filters
The dashboard includes a dynamic filter bar that triggers updates automatically without page reloads:
* **Airport Selection:** Dropdown menus for **Origin** and **Destination**, pre-configured with major Bulgarian airports (LBSF, LBPD, LBBG, LBWN, LBGO) and key regional hubs (LTFM, LTFJ, LTAI).
* **Toggle Switches:** Checkboxes to instantly isolate **Regulated** flights, **Violations**, or **FLS** (Flight Suspension) statuses.

### Real-Time Statistics
Summary tiles at the top of the results page provide an immediate overview of the filtered dataset:
* **Total Flights:** Overall count of flights matching the current criteria.
* **Bulgarian Violations:** Specific count of timing violations originating from Bulgarian airports.
* **FLS Count:** Total number of suspended flights from Bulgaria.
* **Regulated Count:** Number of flights subject to ATFM (Air Traffic Flow Management) regulations.

### Visual Feedback System
To help users identify critical data points quickly, the results table uses automated styling:
* **Critical Violations:** Rows marked as "Violated" are highlighted with a **light red background**

*Note: The pipeline was specialized to be used in Bulgaria and therefore is in Bulgarian language*

![alt text](image.png)
