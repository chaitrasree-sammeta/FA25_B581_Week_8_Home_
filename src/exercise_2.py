import requests
import json

BASE_URL = "http://159.203.105.138:8080/fhir/"
HEADERS = {"Accept": "application/fhir+json", "Content-Type": "application/fhir+json"}

MY_PATIENT_PROFILE = "http://159.203.105.138:8080/fhir/StructureDefinition/my-patient-profile"
MY_CONDITION_PROFILE = "http://159.203.105.138:8080/fhir/StructureDefinition/my-condition-profile"

print("Exercise 2: Profiles, Validation, Linking, and _include ")

# TASK A: Create and Validate Patient
print(" A) Create and Validate Patient ")

try:
    with open("data/patient.json") as f:
        patient_data = json.load(f)
    patient_data.pop("id", None)

    print("1. Validating patient against my-patient-profile")
    validate_patient = requests.post(
        f"{BASE_URL}Patient/$validate",
        headers=HEADERS,
        json=patient_data,
        params={"profile": MY_PATIENT_PROFILE}
    )
    print(f"   Validation Status: {validate_patient.status_code}")

    if validate_patient.status_code == 200:
        errors = [i for i in validate_patient.json().get("issue", []) if i.get("severity") == "error"]

        if not errors:
            print("Patient validation passed")

            print("2. Creating patient")
            create_patient = requests.post(f"{BASE_URL}Patient", headers=HEADERS, json=patient_data)
            print(f"Create Status: {create_patient.status_code}")

            if create_patient.status_code == 201:
                patient = create_patient.json()
                patient_id = patient["id"]
                name = patient["name"][0]
                full_name = " ".join(name.get("given", []) + [name.get("family", "")])
                print(f"Patient created ID: {patient_id}")
                print(f"Name: {full_name}")
            else:
                patient_id = None
        else:
            print("    Patient validation failed:")
            for error in errors:
                print(f"     - {error.get('diagnostics')}")
            patient_id = None
    else:
        print("Validation request failed")
        patient_id = None

except (FileNotFoundError, json.JSONDecodeError) as e:
    print(f" Error: {e}")
    patient_id = None


# TASK B: Create and Validate Condition
if patient_id:
    print("B) Create and Validate Condition")

    try:
        with open("data/condition.json") as f:
            condition_data = json.load(f)
        condition_data.pop("id", None)
        condition_data["subject"]["reference"] = f"Patient/{patient_id}"

        snomed_code = condition_data["code"]["coding"][0]["code"]
        condition_name = condition_data["code"]["coding"][0].get("display", "Unknown")

        print("1. Validating condition against my-condition-profile")
        validate_condition = requests.post(
            f"{BASE_URL}Condition/$validate",
            headers=HEADERS,
            json=condition_data,
            params={"profile": MY_CONDITION_PROFILE}
        )
        print(f"Validation Status: {validate_condition.status_code}")

        if validate_condition.status_code == 200:
            errors = [i for i in validate_condition.json().get("issue", []) if i.get("severity") == "error"]

            if not errors:
                print("Condition validation passed")

                print("2. Creating condition")
                create_condition = requests.post(f"{BASE_URL}Condition", headers=HEADERS, json=condition_data)
                print(f"Create Status: {create_condition.status_code}")

                if create_condition.status_code == 201:
                    condition_id = create_condition.json()["id"]
                    print(f"Condition created ID: {condition_id}")
                    print(f"Condition: {condition_name}")
                    print(f"Linked to Patient: {patient_id}")
                else:
                    snomed_code = "298382003"
            else:
                print("Condition validation failed:")
                for error in errors:
                    print(f"- {error.get('diagnostics')}")
                snomed_code = "298382003"
        else:
            print("Validation request failed")
            snomed_code = "298382003"

    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f" Error: {e}")
        snomed_code = "298382003"
else:
    print("Skipped - No patient created")
    snomed_code = "298382003"

# TASK C: Search with _include
print(f" C) Search Conditions with Patients (_include) ")
print(f"Searching for SNOMED code: {snomed_code}")

response = requests.get(f"{BASE_URL}Condition", headers=HEADERS,
                       params={"code": snomed_code, "_include": "Condition:subject"})
print(f"Search Status: {response.status_code}")

if response.status_code == 200:
    entries = response.json().get("entry", [])
    print(f"\n Found {len(entries)} entries in bundle")

    conditions = [e["resource"] for e in entries if e["resource"]["resourceType"] == "Condition"]
    patients = {e["resource"]["id"]: e["resource"] for e in entries if e["resource"]["resourceType"] == "Patient"}

    print(f" Conditions: {len(conditions)}")
    print(f" Patients: {len(patients)}\n")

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
            print(f"PATIENT:")
            print(f"Name: {full_name}")
            print(f"Gender: {patient.get('gender', 'N/A')}")
            print(f"Birth: {patient.get('birthDate', 'N/A')}")
        else:
            print(f"PATIENT: {patient_id} (not found in bundle)")

        print()

print("Exercise 2 Complete ")