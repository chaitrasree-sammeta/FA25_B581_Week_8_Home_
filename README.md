# FHIR REST API Operations - Week 8 Assignment

## Overview

This assignment helped me learn how to connect to a FHIR R4 server and perform different operations using both Postman and Python. The goal was to practice how real healthcare systems exchange data using RESTful APIs. The assignment had two main exercises:

- **Exercise 1**: Performing basic REST operations like `GET`, `POST`, searching, sorting, and filtering
- **Exercise 2**: Validating FHIR resources using profiles, linking related resources, and using `_include` to retrieve related data

The workflow involved first testing all endpoints in Postman to understand their structure and expected responses, then implementing the same operations in Python using the `requests` library.


## Exercise 1: REST Search Basics

### Tasks Overview

Exercise 1 consisted of six tasks that covered fundamental FHIR REST operations:

1. **Search for a Condition by ID**: Retrieve a specific Condition resource using `GET /Condition/{id}`
2. **POST a new Practitioner**: Create a new practitioner resource from a JSON file
3. **Search Practitioners by _lastUpdated**: Find recently updated practitioners using temporal search parameters
4. **Search female Patients within birthdate range**: Filter patients by gender and birth date range
5. **Sort Practitioners by name**: Use `_sort` parameter to order search results
6. **Limit male Patient results**: Use `_count` parameter to control result set size

### Implementation Approach

For each task, I followed this process:

1. **Postman Testing**: Tested each endpoint with proper headers and parameters
2. **Python Implementation**: Created functions using the `requests` library
3. **Verification**: Printed status codes and responses to confirm correct behavior

All requests used these required headers:
```python
HEADERS = {
    "Accept": "application/fhir+json",
    "Content-Type": "application/fhir+json"
}
```

### Code Structure

I organized my code with a function for each task:

```python
def get_condition_by_id(base_url, condition_id):
    url = f"{base_url}Condition/{condition_id}"
    return requests.get(url, headers=HEADERS)

def create_practitioner(base_url, practitioner_data):
    url = f"{base_url}Practitioner"
    return requests.post(url, headers=HEADERS, json=practitioner_data)

# Example usage
print("Task 1: Search Condition by ID")
response = get_condition_by_id(BASE_URL, "11")
print(f"Status: {response.status_code}")
```

### Issues Encountered and Solutions

#### 1. Parameter Syntax Errors

**Problem**: Initially used incorrect query string format for search parameters

**Solution**: Used Python's `params` dictionary instead of manually building query strings:
```python
# Wrong approach
url = f"{BASE_URL}Patient?gender=female&birthdate=ge1990-01-01"

# Correct approach
params = {
    "gender": "female",
    "birthdate": ["ge1990-01-01", "le2000-12-31"]
}
response = requests.get(f"{BASE_URL}Patient", headers=HEADERS, params=params)
```

#### 2. Date Format Issues

**Problem**: Server rejected date comparisons without proper prefixes

**Solution**: Learned FHIR requires prefixes like `gt` (greater than), `ge` (greater or equal), `le` (less or equal):
```python
params = {"_lastUpdated": "gt2025-10-23"}  
```

#### 3. Understanding Bundle Responses

**Problem**: Expected single resource but received Bundle structure

**Solution**: Learned to parse Bundle entries:
```python
bundle = response.json()
entries = bundle.get("entry", [])
for entry in entries:
    resource = entry["resource"]

```

### Key Learnings

- **HTTP Status Codes**: 
  - `200 OK`: Successful GET request
  - `201 Created`: Successful POST request
  - `404 Not Found`: Resource doesn't exist
  
- **FHIR Search Parameters**: Understanding `_count`, `_sort`, `_lastUpdated`, and comparison operators

- **Bundle Structure**: Most searches return a Bundle containing multiple resource entries

- **Query Parameter Format**: Proper use of FHIR search parameter syntax with prefixes


## Exercise 2: Profiles, Validation, Linking, and _include

### Tasks Overview

Exercise 2 focused on three main tasks:

**A) Create and Validate Patient**
- Create a Patient resource that conforms to `my-patient-profile`
- Use the `$validate` operation before creation
- Handle validation errors and only create if validation passes

**B) Create and Validate Condition**
- Create a Condition resource that conforms to `my-condition-profile`
- Link the Condition to the Patient created in Task A
- Validate before creation

**C) Search with _include**
- Search for Conditions by SNOMED CT code
- Use `_include=Condition:subject` to retrieve associated Patient resources
- Display results in a clinician-friendly format

### Implementation Steps

1. Created JSON files in `data/` directory:
   - `patient_task2.json`: Patient resource with required fields
   - `condition_task2.json`: Condition resource template

2. Implemented validation workflow:
```python
# Validate first
validate_response = requests.post(
    f"{BASE_URL}Patient/$validate",
    headers=HEADERS,
    json=patient_data,
    params={"profile": MY_PATIENT_PROFILE}
)

# Check for errors
errors = [i for i in validate_response.json().get("issue", []) 
          if i.get("severity") == "error"]

# Only create if validation passes
if not errors:
    create_response = requests.post(
        f"{BASE_URL}Patient",
        headers=HEADERS,
        json=patient_data
    )
```

3. Linked resources using reference fields:
```python
condition_data["subject"]["reference"] = f"Patient/{patient_id}"
```

4. Implemented `_include` search:
```python
params = {
    "code": snomed_code,
    "_include": "Condition:subject"
}
response = requests.get(f"{BASE_URL}Condition", headers=HEADERS, params=params)
```

### Validation Errors and Resolutions

#### Error 1: Missing Required Fields

**Validation Response**:
```
Patient.deceased[x]: minimum required = 1, but only found 0
Patient.address: minimum required = 1, but only found 0
```

**Solution**: Added missing mandatory fields to patient JSON:
```json
{
  "deceasedBoolean": false,
  "address": [{
    "use": "home",
    "type": "both",
    "text": "123 Main Street, Trivandrum, Kerala, India",
    "line": ["123 Main Street"],
    "city": "Trivandrum",
    "district": "Thiruvananthapuram",
    "state": "Kerala",
    "postalCode": "695001",
    "country": "India"
  }]
}
```

#### Error 2: Missing Condition Fields

**Validation Response**:
```
Condition.severity: minimum required = 1, but only found 0
Condition.bodySite: minimum required = 1, but only found 0
```

**Solution**: Added required fields with proper SNOMED CT codes:
```json
{
  "severity": {
    "coding": [{
      "system": "http://snomed.info/sct",
      "code": "6736007",
      "display": "Moderate"
    }]
  },
  "bodySite": [{
    "coding": [{
      "system": "http://snomed.info/sct",
      "code": "421060004",
      "display": "Left lower leg structure"
    }]
  }]
}
```

#### Error 3: Missing Text Narrative

**Validation Warning**:
```
A resource should have narrative for robust management
```

**Solution**: Added text narrative for both resources:
```json
{
  "text": {
    "status": "generated",
    "div": "<div xmlns=\"http://www.w3.org/1999/xhtml\">Patient: Dhoni Singh</div>"
  }
}
```

### SNOMED CT Code Selection

**Code Chosen**: `128053003`

**Display Name**: "Deep venous thrombosis (disorder)"

**Rationale**: I selected this code because:
- It represents a specific, clinically significant condition
- DVT is relatively uncommon, ensuring uniqueness on the server
- It's a real medical condition that would require proper documentation
- The code is valid in SNOMED CT terminology

### Patient Details

The patient I created has the following information:

- **Name**: Dhoni Singh
- **Gender**: Male
- **Birth Date**: 1983-06-15
- **Patient ID**: 446 (server-assigned)
- **Address**: 123 Main Street, Trivandrum, Kerala, India
- **Deceased Status**: False

### Ensuring Uniqueness

To guarantee my Condition resource was unique, I used:

1. **Specific SNOMED CT code**: `128053003` (Deep venous thrombosis)
2. **Unique onset timestamp**: `2025-10-25T14:30:45+00:00`
3. **Patient reference**: Linked to my newly created Patient/446
4. **Specific body site**: Left lower leg structure

This combination ensured no duplicate conditions existed on the server.

### Search Query and Results

**Query Used**:
```
GET http://159.203.105.138:8080/fhir/Condition?code=128053003&_include=Condition:subject
```

**Formatted Output Example**:

```python

 C) Search Conditions with Patients (_include) 
Searching for SNOMED code: 128053003
Search Status: 200

 Found 4 entries in bundle
 Conditions: 2
 Patients: 2

CONDITION 440:
  Diagnosis: Deep venous thrombosis (disorder)
  Onset: 2025-10-25T14:30:45+00:00
  Severity: Moderate
  PATIENT:
    Name: Dhoni Singh
    Gender: male
    Birth: 1983-06-15

CONDITION 447:
  Diagnosis: Deep venous thrombosis (disorder)
  Onset: 2025-10-25T14:30:45+00:00
  Severity: Moderate
  PATIENT:
    Name: Dhoni Singh
    Gender:male
    Birth: 1983-06-15
```

**Code Snippet for Display Logic**:
```python
for condition in conditions:
    cond_id = condition["id"]
    cond_name = condition["code"]["coding"][0].get("display", "Unknown")
    patient_id = condition["subject"]["reference"].replace("Patient/", "")

    print(f"CONDITION {cond_id}:")
    print(f"  Diagnosis: {cond_name}")
    print(f"  Onset: {condition.get('onsetDateTime', 'N/A')}")
    print(f"  Severity: {condition.get('severity', {}).get('coding', [{}])[0].get('display', 'N/A')}")

    patient = patients.get(patient_id)
    if patient:
        name = patient["name"][0]
        full_name = " ".join(name.get("given", []) + [name.get("family", "")])
        print(f"  PATIENT:")
        print(f"Name: {full_name}")
        print(f"Gender: {patient.get('gender', 'N/A')}")
        print(f"Birth: {patient.get('birthDate', 'N/A')}")
    print()
```
### Key Learnings from Exercise 2

1. **Profile Validation**: 
   - Profiles define constraints beyond base FHIR specification
   - `$validate` operation returns OperationOutcome with severity levels
   - Must fix "error" severity issues before resource creation

2. **Resource Linking**:
   - References use format `ResourceType/id`
   - Subject field in Condition links to Patient
   - Proper linking enables `_include` functionality

3. **_include Parameter**:
   - Reduces API calls by retrieving related resources
   - Format: `_include=ResourceType:searchParameter`
   - Returns Bundle with multiple resource types

4. **OperationOutcome Interpretation**:
   - **error**: Must be fixed
   - **warning**: Should be addressed
   - **information**: Nice to have

5. **SNOMED CT Codes**:
   - Standardized medical terminology
   - Required for interoperability
   - Must use valid codes from SNOMED CT system

## Conclusion

This assignment provided hands-on experience with FHIR RESTful APIs and healthcare data interoperability. Key takeaways include:

- Understanding FHIR resource structure and Bundle responses
- Implementing search operations with various parameters
- Validating resources against custom profiles
- Linking related resources properly
- Using `_include` to optimize data retrieval

The combination of Postman testing and Python implementation helped solidify understanding of FHIR operations and prepare for real-world healthcare integration scenarios.

## GitHub Repository

All code and documentation has been committed to:

```
https://github.com/chaitrasree-sammeta/FA25_B581_Week_8_Home_
```

### Repository Structure

```
FA25_B581_Week_8_Home/
├── src/
│   ├── exercise_1.py          # REST operations implementation
│   └── exercise_2.py          # Profile validation and _include
├── data/
│   ├── practitioner.json      # Practitioner data for Exercise 1
│   ├── patient_task2.json     # Patient data for Exercise 2
│   └── condition_task2.json   # Condition data for Exercise 2
├── .gitignore
└── README.md                  # This file
```

### Files Included

- **`src/exercise_1.py`**: Implementation of all 6 REST operations
- **`src/exercise_2.py`**: Profile validation, resource linking, and _include search
- **`data/practitioner.json`**: Practitioner resource for Exercise 1 Task 2
- **`data/patient_task2.json`**: Patient resource conforming to my-patient-profile
- **`data/condition_task2.json`**: Condition resource conforming to my-condition-profile
- **`.gitignore`**: Git ignore file
- **`README.md`**: Complete documentation of implementation and learnings