# Combined Task Prompt Documentation (Extraction and Comparison)

This document describes the complete prompt structure used for the combined extraction and comparison task, which produces structured output following the `ExtractAndCompareHazard` schema.

## Overview

The combined task performs two operations in a single LLM call:
1. **Visual Extraction**: Extract safety hazard information from an image
2. **Text Comparison**: Compare the extracted information with provided text descriptions

The output must strictly follow the `ExtractAndCompareHazard` schema structure.

---

## Complete Prompt Structure

### TASK 1: VISUAL EXTRACTION

You are a safety expert analyzing an image frame-by-frame. Provide precise, observation-based notes based on the extraction schema field descriptions.

**GUIDELINES**
- Use clear, domain-specific terms and stay faithful to the visual evidence.
- When something is not visible, output an empty list or a short string such as "Not visible" instead of hallucinating.
- Follow the field descriptions in the schema for detailed requirements.

---

### TASK 2: TEXT COMPARISON

You are a safety report evaluator comparing an image with provided descriptions. Assess how well the descriptions match what is visible in the image and provide structured comparison results based on the comparison schema field descriptions.

**Input Descriptions:**
- Hazard: "{hazard_description}"
- Violation: "{violation_description}"
- Sub-violation: "{sub_violation_description}"
- Quick Action: "{quick_action_description}"

**GUIDELINES**
- Follow the schema field descriptions for detailed requirements.
- For suggestions: use reference data when provided, otherwise use schema enum values.
- If a description is missing, set appropriate defaults as specified in the schema.
- For all `overall_match_score` fields: use the OverallMatch enum value (STRONG_MISMATCH, MISMATCH, PARTIAL_MATCH, or MATCH) based on the four-point Likert scale criteria. The enum values are automatically converted to integers (0, 25, 50, 100) for post-processing.

**=== REFERENCE DATA (for violation_check suggestions) ===**
Available violation and sub-violation pairs:
```json
{
  "APD": [
    "Tidak menggunakan APD",
    "Mematikan pelindung, sistem alarm atau alat pelindung",
    "Melepas pelindung, sistem alarm atau alat pelindung peralatan pelindung diri tidak tersedia",
    "Cara Penggunaan APD",
    "Kesesuaian dan Kelayakan APD"
  ],
  "Bahaya Biologi": [
    "Terdapat tanaman merambat yang lebat di area kerja yang berpotensi menjadi sarang ular"
  ],
  "Bahaya Eletrikal": [
    "Pengamanan peralatan listrik"
  ],
  "DDP : Bekerja di Dekat Air": [
    "Bekerja tidak sesuai kompetensi"
  ],
  "DDP : Kelayakan dan Pengoperasian Kendaraan / Unit": [
    "Tidak menggunakan APD sesuai standard"
  ],
  "External Issue": [
    "External Issue"
  ],
  "Fasilitas Gudang Handak": [
    "Perawatan tanggul tidak dilakukan"
  ],
  "Fasilitas WMP": [
    "[ENV] Sedimentasi tinggi pada kompartemen settling pond"
  ],
  "Fasilitas Workshop": [
    "[ENV] Saluran Air/Drainase untuk fasilitas workshop tersumbat"
  ],
  "In Cabin Camera": [
    "Tidak dilakukan follow up abnormal aktivitas yang terekam",
    "Terekam abnormal aktivitas"
  ],
  "Kelayakan/Penggunaan Tools": [
    "Kesesuaian penggunaan Supporting Tools"
  ],
  "Kelengkapan tanggap darurat": [
    "Alat Tanggap Darurat Belum dilakukan Inspeksi",
    "Fire Apparatus",
    "Eye Wash"
  ],
  "Kondisi Kendaraan/unit": [
    "Kelayakan Kendaraan/Unit"
  ],
  "Pembelian, Penanganan bahan dan kendali bahan": [
    "Penyimpanan bahan dengan tidak tepat"
  ],
  "Pelanggaran bekerja di ketinggian": [
    "Bekerja tanpa safety body harness",
    "Penggunaan safety body harness tidak double lanyard"
  ],
  "Pelanggaran Dumping di Disposal": [
    "Karyawan tidur di area disposal",
    "Tidak ada bendera batas dumping",
    "Bendera Batas Dumping tidak di update",
    "Tidak terdapat pita batas penimbunan",
    "Dumping melewati bibir tebing (crest line)",
    "Overdump"
  ],
  "Pelanggaran OB Removal atau Coal Getting": [
    "Top Loading tanpa tanggul belakang HD",
    "Terdapat unit parkir di dekat tebing (kurang dari 1,5 tinggi tebing)"
  ],
  "Pengawasan": [
    "Tidak mengisi Form/Checklist",
    "Kompetensi Pengawas (Tidak memiliki kartu kompetensi)",
    "Tidak ada pengawas",
    "Ketidak sesuaian dengan Plan (e.g DOP, Design, dll.)",
    "Pengawas Pekerjaan yang tidak memadai",
    "Pengawas berada di luar kabin atau pos pengawas di area Pit",
    "Tidak Ada Traffic Man Yang Mengatur Lalu Lintas",
    "Tanggung jawab tidak memadai",
    "Bahaya di tempat kerja/ bahaya kerja tidak dikenali secara memadai"
  ],
  "Pengelolaan Sampah": [
    "[ENV] Sampah dibuang tidak pada tempat sampah"
  ],
  "Pengoperasian Kendaraan / unit": [
    "Over speed",
    "Melanggar rambu lalu lintas tambang",
    "Fatigue",
    "Jarak Tidak Aman",
    "Pengoperasian Tanpa License (SIMPER Tidak Ada, SIMPER Expired)",
    "Pengoperasian Tanpa Sabuk Pengaman",
    "Melakukan kegiatan lain saat mengoperasikan unit",
    "Komunikasi 2 arah",
    "Membiarkan engine menyala",
    "Tidak ada SKO / SKO Expired",
    "Meninggalkan kunci kontak di unit/kendaraan pada saat parkir",
    "Melakukan kegiatan makan/minum",
    "Melintas pada Jalur Berlawanan"
  ],
  "Perawatan Jalan": [
    "Boulder"
  ],
  "Perlengkapan_Mesin_atau_Peralatan": [
    "Pelepasan komponen-komponen yang tidak memadai atau penggantian komponen-komponen yang tidak sesuai",
    "Penyesuaian/ perbaikan/ pemeliharaan yang tidak memadai",
    "Ketersediaan alat tidak memadai"
  ],
  "Rambu": [
    "Posisi Rambu tidak sesuai"
  ],
  "Standar Road Management": [
    "Drainase tersumbat pada jalan angkut",
    "Terdapat undulating di sepanjang jalan angkut"
  ]
}
```

**=== REFERENCE DATA (for quick_action_check suggestions) ===**
Available QuickAction values:
  1. "No quick action description provided"
  2. "Pekerjaan dilanjutkan setelah perbaikan langsung."
  3. "STOP pekerjaan sampai temuan diperbaiki"
  4. "Tidak diperlukan intervensi"
  5. "Fatigue Test"
  6. "Komunikasi 2 arah"
  7. "Coaching"
  8. "STOP Pekerjaan"
  9. "Atur kecepatan dan jarak"
  10. "Parkir Fatigue"

**=== REFERENCE DATA (for observation_tools_check suggestions) ===**
Available ObservationTools values:
  1. "Real Time - Kamera"
  2. "Real Time - Mining Eyes"
  3. "Post Event - DMS"
  4. "Pengawasan Langsung"
  5. "Post Event - Drone"
  6. "Real Time - DMS"
  7. "Post Event - BeGesit"
  8. "Post Event - CCTV Support"
  9. "Real Time - CCTV Portable"
  10. "Post Event - Mining Eyes"
  11. "Real Time - CCTV Support"
  12. "Post Event - CCTV Portable"
  13. "Coaching - Interaksi Langsung"
  14. "Real Time - Drone"
  15. "Real Time - Teropong"
  16. "Compliance Assesment"
  17. "Coaching - Pertemuan Virtual"

---

### === SINGLE RESPONSE REQUIREMENT ===

**CRITICAL: You MUST return ONE structured object that follows the ExtractAndCompareHazard schema exactly.**

**Output Structure Requirements:**

1. **All extraction fields** (from TASK 1) must be filled using visual evidence:
   - `image_properties`: Properties of the image (scale, source, lighting, image_quality)
   - `composition`: Central object and surrounding objects
   - `people_ppe`: Information about people, activities, and PPE equipment
   - `vehicles`: List of vehicle/heavy equipment units
   - `traffic_control`: List of traffic control objects
   - `access_infra`: List of infrastructure elements
   - `environment`: Environment information and surrounding conditions
   - `initial_interpretation`: Initial interpretation based on the image alone

2. **Comparison result** (from TASK 2) must be included as `comparison_result` with ALL FIVE checks:
   - `description_check`: Comparison between image and hazard description
   - `violation_check`: Comparison between image and violation/sub-violation descriptions
   - `quick_action_check`: Comparison between image and quick action description
   - `observation_tools_check`: Comparison between image and observation tools description
   - `location_description_check`: Quality assessment of location description

**The final output structure MUST match this exact format:**

```json
{
  "image_properties": {
    "scale": "zoom-in" | "zoom-out" | "normal" | "land-only",
    "source": "CCTV fixed" | "CCTV recapture" | "Handheld" | "Drone" | "Other",
    "lighting": "Daylight" | "Nightlight" | "Indoor" | "Outdoor" | "Low light" | "Backlight" | "Other",
    "image_quality": "Clear" | "Blurry" | "Motion blur" | "Low quality" | "High quality" | "Other"
  },
  "composition": {
    "central_object": {
      "name": "string",
      "shape": "string",
      "material": "string",
      "estimated_size": "string"
    },
    "surrounding_objects": ["string"],
    "activities": ["string"],
    "relationships": ["string"],
    "area_condition": "string"
  },
  "people_ppe": {
    "person_count": 0,
    "activities": ["string"],
    "ppe_equipment": {
      "safety_helmet": { "detected": true, "color": "string", "properly_worn": true, "description": "string" },
      "safety_glass": { "detected": true, "color": "string", "properly_worn": true, "description": "string" },
      "reflective_vest": { "detected": true, "color": "string", "properly_worn": true, "description": "string" },
      "gloves": { "detected": true, "color": "string", "properly_worn": true, "description": "string" },
      "safety_boots": { "detected": true, "color": "string", "properly_worn": true, "description": "string" },
      "safety_harness": { "detected": true, "color": "string", "properly_worn": true, "description": "string" },
      "respiratory_mask": { "detected": true, "color": "string", "properly_worn": true, "description": "string" },
      "earplugs": { "detected": true, "color": "string", "properly_worn": true, "description": "string" }
    },
    "people_relationships": ["string"],
    "hazard_potential": ["string"]
  },
  "vehicles": [
    {
      "type": "string",
      "attributes": ["string"],
      "position": "string",
      "operation_status": "string",
      "inter_unit_distance": "string"
    }
  ],
  "traffic_control": ["string"],
  "access_infra": ["string"],
  "environment": {
    "composition": "string",
    "type": "natural" | "artificial" | "mixed",
    "condition": "string",
    "size": "string"
  },
  "initial_interpretation": {
    "brief_summary": "string",
    "main_hazard_potentials": ["string"],
    "supporting_hazard_factors": ["string"],
    "estimated_risk_category": "low" | "medium" | "high"
  },
  "comparison_result": {
    "description_check": {
      "input_description_text": "string (copied from user input)",
      "overall_match_score": "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH",
      "matching_claims": ["string"],
      "non_matching_claims": ["string"],
      "additional_image_info": ["string"],
      "reasoning": "string"
    },
    "violation_check": {
      "input_violation_text": "string (copied from user input)",
      "input_sub_violation_text": "string (copied from user input)",
      "overall_match_score": "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH",
      "matching_claims": ["string"],
      "non_matching_claims": ["string"],
      "additional_image_info": ["string"],
      "suggestions": {
        "violation_text": "string (must be exact key from reference data)",
        "sub_violation_text": "string (must be from the list under that key)"
      }
    },
    "quick_action_check": {
      "input_quick_action": "string (copied from user input)",
      "overall_match_score": "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH",
      "matching_claims": ["string"],
      "non_matching_claims": ["string"],
      "additional_image_info": ["string"],
      "suggestions": "string (must be one of the QuickAction enum values)"
    },
    "observation_tools_check": {
      "input_observation_tools": "string (copied from user input)",
      "overall_match_score": "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH",
      "matching_claims": ["string"],
      "non_matching_claims": ["string"],
      "additional_image_info": ["string"],
      "suggestions": "string (must be one of the ObservationTools enum values)"
    },
    "location_description_check": {
      "input_location_description": "string (copied from user input)",
      "overall_match_score": "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH",
      "reasoning": "string"
    }
  },
  "analysis_result": {
    "field_consistency_analysis": { ... },
    "image_relevance_analysis": { ... },
    "description_completeness_analysis": { ... },
    "final_score": 0-100
  }
}
```

**IMPORTANT CONSTRAINTS:**

1. **Enum Values**: All enum fields MUST use exact values as specified:
   - `scale`: Must be one of "zoom-in", "zoom-out", "normal", "land-only"
   - `source`: Must be one of "CCTV fixed", "CCTV recapture", "Handheld", "Drone", "Other"
   - `lighting`: Must be one of "Daylight", "Nightlight", "Indoor", "Outdoor", "Low light", "Backlight", "Other"
   - `image_quality`: Must be one of "Clear", "Blurry", "Motion blur", "Low quality", "High quality", "Other"
   - `estimated_risk_category`: Must be one of "low", "medium", "high"
   - `overall_match_score`: Must be one of the OverallMatch enum values: "STRONG_MISMATCH", "MISMATCH", "PARTIAL_MATCH", or "MATCH". These are automatically converted to integers (0, 25, 50, 100) for post-processing.
   - `suggestions` in `violation_check`: Must use exact keys and values from the reference data JSON above
   - `suggestions` in `quick_action_check`: Must be one of the QuickAction enum values listed above
   - `suggestions` in `observation_tools_check`: Must be one of the ObservationTools enum values

2. **Missing Descriptions**: If a description was not provided (shows as "No [type] description provided for comparison"), you MUST still include all five checks in `comparison_result`:
   - Set `input_description_text`, `input_violation_text`, `input_sub_violation_text`, `input_quick_action`, `input_observation_tools`, or `input_location_description` to the placeholder text
   - Provide reasonable defaults based on what you can see in the image
   - Use appropriate enum values for suggestions
   - Provide `overall_match_score` using OverallMatch enum value based on image analysis

3. **No Additional Prose**: Return ONLY the structured JSON object. Do not include any explanations, comments, or additional text outside the JSON structure.

4. **Complete Structure**: Every field in the schema must be present. Do not omit any fields, even if they are empty lists or default values.

---

## Example Output

Here is an example of a complete valid output:

```json
{
  "image_properties": {
    "scale": "normal",
    "source": "Handheld",
    "lighting": "Daylight",
    "image_quality": "Clear"
  },
  "composition": {
    "central_object": {
      "name": "Excavator",
      "shape": "Large construction vehicle with arm and bucket",
      "material": "Steel and metal",
      "estimated_size": "Large, approximately 5m x 3m"
    },
    "surrounding_objects": ["Safety cones", "Warning signs", "Barricades"],
    "activities": ["Excavation work", "Material handling"],
    "relationships": ["Excavator positioned near safety barriers"],
    "area_condition": "Active construction zone with safety barriers"
  },
  "people_ppe": {
    "person_count": 2,
    "activities": ["Operating equipment", "Supervising"],
    "ppe_equipment": {
      "safety_helmet": {
        "detected": true,
        "color": "White",
        "properly_worn": true,
        "description": "Hard hat with company logo"
      },
      "safety_glass": {
        "detected": true,
        "color": "Clear",
        "properly_worn": true,
        "description": "Safety glasses"
      },
      "reflective_vest": {
        "detected": true,
        "color": "Orange",
        "properly_worn": true,
        "description": "High-visibility vest"
      },
      "gloves": {
        "detected": true,
        "color": "Brown",
        "properly_worn": true,
        "description": "Work gloves"
      },
      "safety_boots": {
        "detected": true,
        "color": "Black",
        "properly_worn": true,
        "description": "Steel-toed boots"
      },
      "safety_harness": {
        "detected": false,
        "color": "N/A",
        "properly_worn": false,
        "description": "Not visible"
      },
      "respiratory_mask": {
        "detected": false,
        "color": "N/A",
        "properly_worn": false,
        "description": "Not visible"
      },
      "earplugs": {
        "detected": false,
        "color": "N/A",
        "properly_worn": false,
        "description": "Not visible"
      }
    },
    "people_relationships": ["Operator and spotter working together"],
    "hazard_potential": ["Moving machinery", "Falling objects"]
  },
  "vehicles": [
    {
      "type": "Excavator",
      "attributes": ["Open cab", "Extended arm", "Large bucket"],
      "position": "Center of image",
      "operation_status": "Active",
      "inter_unit_distance": "N/A"
    }
  ],
  "traffic_control": ["Safety cones", "Warning signs"],
  "access_infra": ["Barricades", "Designated walkway"],
  "environment": {
    "composition": "Construction site with soil and gravel",
    "type": "Artificial",
    "condition": "Dry and dusty",
    "size": "Large"
  },
  "initial_interpretation": {
    "brief_summary": "Construction site with heavy machinery and workers",
    "main_hazard_potentials": ["Heavy machinery operation", "Falling objects"],
    "supporting_hazard_factors": ["Dusty conditions", "Multiple workers"],
    "estimated_risk_category": "medium"
  },
    "comparison_result": {
      "description_check": {
        "input_description_text": "Operator berdiri dekat bucket excavator aktif.",
        "overall_match_score": "PARTIAL_MATCH",
        "matching_claims": ["Operator terlihat di area kerja", "Ada bucket excavator aktif"],
        "non_matching_claims": ["Operator tanpa alat pelindung"],
        "additional_image_info": ["Ada spotter kedua di sisi kiri", "Terdapat tumpukan material longgar"],
        "reasoning": "Description partially matches the image. Operator and excavator are visible, but operator is wearing PPE contrary to description claim."
      },
      "violation_check": {
        "input_violation_text": "Jarak aman operator tidak dijaga",
        "input_sub_violation_text": "Tidak ada spotter saat alat bergerak",
        "overall_match_score": "MATCH",
        "matching_claims": ["Operator berada dekat bucket"],
        "non_matching_claims": ["Tidak ada spotter - spotter terlihat di gambar"],
        "additional_image_info": ["Bucket mengayun membawa material"],
        "suggestions": {
          "violation_text": "Pengawasan",
          "sub_violation_text": "Tidak ada pengawas"
        }
      },
      "quick_action_check": {
        "input_quick_action": "Segera hentikan pekerjaan dan evaluasi area.",
        "overall_match_score": "MATCH",
        "matching_claims": ["Hentikan pekerjaan", "Evaluasi area"],
        "non_matching_claims": [],
        "additional_image_info": ["Rambu peringatan sementara dapat dipasang"],
        "suggestions": "Coaching"
      },
      "observation_tools_check": {
        "input_observation_tools": "Real Time - Kamera",
        "overall_match_score": "MATCH",
        "matching_claims": ["Image appears to be from real-time camera source"],
        "non_matching_claims": [],
        "additional_image_info": ["Image quality suggests fixed camera installation"],
        "suggestions": "Real Time - Kamera"
      },
      "location_description_check": {
        "input_location_description": "Pit EFG, Front Dumping",
        "overall_match_score": "MATCH",
        "reasoning": "Location description is clear and matches visible pit area, though more specific coordinates could improve precision."
      }
    },
    "analysis_result": {
      "field_consistency_analysis": {
        "description_check": {
          "score": 65,
          "reasoning": "Partial match with some inconsistencies in PPE claims."
        },
        "violation_check": {
          "score": 75,
          "reasoning": "Good match but spotter claim is incorrect."
        },
        "quick_action_check": {
          "score": 80,
          "reasoning": "Strong match with image context."
        },
        "observation_tools_check": {
          "score": 85,
          "reasoning": "Good match with image source characteristics."
        },
        "location_description_check": {
          "score": 70,
          "reasoning": "Adequate but could be more specific."
        },
        "overall_score": {
          "total": 75,
          "break_down": {
            "description_check": 15.0,
            "violation_check": 17.3,
            "quick_action_check": 18.5,
            "observation_tools_check": 19.6,
            "location_description_check": 16.2
          }
        },
        "feedback": {
          "positive_feedback": ["Good overall consistency", "Quick action matches well"],
          "corrections": ["Verify spotter presence claims", "Improve location specificity"]
        }
      },
      "image_relevance_analysis": {
        "people_score": {
          "score": 80,
          "reasoning": "People are clearly visible with good detail on activities and PPE."
        },
        "vehicles_score": {
          "score": 85,
          "reasoning": "Excavator is clearly visible with good detail on position and operation status."
        },
        "traffic_control_score": {
          "score": 60,
          "reasoning": "Limited traffic control elements visible, some may be outside frame."
        },
        "infrastructure_access_score": {
          "score": 70,
          "reasoning": "Some infrastructure visible but limited context."
        },
        "environment_score": {
          "score": 75,
          "reasoning": "Environment conditions are visible with adequate detail."
        },
        "composition_score": {
          "score": 80,
          "reasoning": "Good composition with key elements properly framed."
        },
        "overall_score": {
          "total": 75,
          "break_down": {
            "people_score": 13.3,
            "vehicles_score": 14.2,
            "traffic_control_score": 10.0,
            "infrastructure_access_score": 11.7,
            "environment_score": 12.5,
            "composition_score": 13.3
          }
        },
        "feedback": {
          "positive_feedback": ["Clear visibility of people and vehicles", "Good lighting"],
          "corrections": ["Could improve angle to show traffic control better"]
        }
      },
      "description_completeness_analysis": {
        "what_score": {
          "score": 85,
          "reasoning": "Hazard description is clear and specific."
        },
        "who_score": {
          "score": 80,
          "reasoning": "People information is present but could be more detailed."
        },
        "when_score": {
          "score": 100,
          "reasoning": "Not applicable - no timestamp provided."
        },
        "where_score": {
          "score": 75,
          "reasoning": "Location information is adequate but could be more specific."
        },
        "why_score": {
          "score": 70,
          "reasoning": "Risk context is mentioned but could be more detailed."
        },
        "how_score": {
          "score": 80,
          "reasoning": "Condition details are present with good specificity."
        },
        "overall_score": {
          "total": 78,
          "break_down": {
            "what_score": 17.0,
            "who_score": 16.0,
            "where_score": 15.0,
            "why_score": 14.0,
            "how_score": 16.0
          }
        },
        "feedback": {
          "positive_feedback": ["Good clarity on hazard description", "Adequate condition details"],
          "corrections": ["Add more specific location coordinates", "Expand risk context explanation"]
        }
      },
      "final_score": 76
    }
}
```

---

## Usage Notes

1. **When using with `with_structured_output`**: The LLM framework will automatically enforce the schema structure, but the prompt should still explicitly request the structure to ensure the LLM understands the requirements.

2. **When using in chat UI directly**: Copy the complete prompt structure above, replacing the placeholder descriptions (`{hazard_description}`, `{violation_description}`, etc.) with actual values or the placeholder text if not provided.

3. **Image Input**: The prompt is designed to work with an image input. In a chat UI, you would typically attach the image along with this prompt.

4. **Validation**: The output must be valid JSON and must pass validation against the `ExtractAndCompareHazard` Pydantic schema. All required fields must be present, and all enum values must match exactly.

---

## Field Descriptions Reference

For detailed field descriptions, refer to the Pydantic schema definitions in `schemas.py`. Each field has a `description` attribute that provides specific requirements for that field.

Key points:
- **image_properties**: Analyze the technical properties of the image itself
- **composition**: Identify the central object and its context
- **people_ppe**: Count people, describe activities, and check all PPE items
- **vehicles**: List all vehicles/heavy equipment with their attributes
- **traffic_control**: List traffic control elements (signs, cones, lights, etc.)
- **access_infra**: List infrastructure elements (bridges, walkways, ladders, etc.)
- **environment**: Describe the surrounding environment
- **initial_interpretation**: Provide safety assessment based on image alone
- **comparison_result**: Compare image with all three provided descriptions (hazard, violation, quick action)

---

## Ready-to-Use Prompt Template for Chat UI

Below is a complete prompt template that you can directly copy and paste into a chat UI. Replace the placeholder values with your actual descriptions or use the default placeholders if not provided.

**Instructions for use:**
1. Attach or provide the image you want to analyze
2. Replace `{hazard_description}` with the actual hazard description, or use "No hazard description provided for comparison" if not available
3. Replace `{violation_description}` with the actual violation description, or use "No violation description provided for comparison" if not available
4. Replace `{sub_violation_description}` with the actual sub-violation description, or use "No sub-violation description provided for comparison" if not available
5. Replace `{quick_action_description}` with the actual quick action description, or use "No quick action description provided" if not available
6. Paste the complete prompt below

---

### Complete Prompt Template

```
=== TASK 1: VISUAL EXTRACTION ===

You are a safety expert analyzing an image frame-by-frame. Provide precise, observation-based notes based on the extraction schema field descriptions.

GUIDELINES
- Use clear, domain-specific terms and stay faithful to the visual evidence.
- When something is not visible, output an empty list or a short string such as "Not visible" instead of hallucinating.
- Follow the field descriptions in the schema for detailed requirements.


=== TASK 2: TEXT COMPARISON ===

You are a safety report evaluator comparing an image with provided descriptions. Assess how well the descriptions match what is visible in the image and provide structured comparison results based on the comparison schema field descriptions.

Input Descriptions:
- Hazard: "{hazard_description}"
- Violation: "{violation_description}"
- Sub-violation: "{sub_violation_description}"
- Quick Action: "{quick_action_description}"
- Observation Tools: "{observation_tools_description}"
- Location Description: "{location_description}"

=== REFERENCE DATA (for violation_check suggestions) ===
Available violation and sub-violation pairs:
[Include the full JSON from ketidaksesuaian_data.json here - see the reference data section above]

=== REFERENCE DATA (for quick_action_check suggestions) ===
Available QuickAction values:
  1. "No quick action description provided"
  2. "Pekerjaan dilanjutkan setelah perbaikan langsung."
  3. "STOP pekerjaan sampai temuan diperbaiki"
  4. "Tidak diperlukan intervensi"
  5. "Fatigue Test"
  6. "Komunikasi 2 arah"
  7. "Coaching"
  8. "STOP Pekerjaan"
  9. "Atur kecepatan dan jarak"
  10. "Parkir Fatigue"

=== REFERENCE DATA (for observation_tools_check suggestions) ===
Available ObservationTools values:
  1. "Real Time - Kamera"
  2. "Real Time - Mining Eyes"
  3. "Post Event - DMS"
  4. "Pengawasan Langsung"
  5. "Post Event - Drone"
  6. "Real Time - DMS"
  7. "Post Event - BeGesit"
  8. "Post Event - CCTV Support"
  9. "Real Time - CCTV Portable"
  10. "Post Event - Mining Eyes"
  11. "Real Time - CCTV Support"
  12. "Post Event - CCTV Portable"
  13. "Coaching - Interaksi Langsung"
  14. "Real Time - Drone"
  15. "Real Time - Teropong"
  16. "Compliance Assesment"
  17. "Coaching - Pertemuan Virtual"

IMPORTANT: You MUST always select from the above list. Do NOT use "Other" or any value not listed above. If none of the options perfectly match, select the closest match from the available list.

GUIDELINES
- Follow the schema field descriptions for detailed requirements.
- For suggestions: use reference data when provided, otherwise use schema enum values.
- If a description is missing, set appropriate defaults as specified in the schema.
- For all `overall_match_score` fields: use the OverallMatch enum value (STRONG_MISMATCH, MISMATCH, PARTIAL_MATCH, or MATCH) based on the four-point Likert scale criteria. The enum values are automatically converted to integers (0, 25, 50, 100) for post-processing.

=== SINGLE RESPONSE REQUIREMENT ===

CRITICAL: You MUST return ONE structured JSON object that follows the ExtractAndCompareHazard schema exactly. 

REQUIREMENTS:
1. All extraction fields (image_properties, composition, people_ppe, vehicles, traffic_control, access_infra, environment, initial_interpretation) must be filled using visual evidence from the image.

2. The comparison_result field MUST contain ALL FIVE checks:
   - description_check: Compare the image with the hazard description
   - violation_check: Compare the image with the violation and sub-violation descriptions
   - quick_action_check: Compare the image with the quick action description
   - observation_tools_check: Compare the image with the observation tools description
   - location_description_check: Evaluate the quality of the location description

3. If a description was not provided (shows placeholder text), you MUST still include all five checks with appropriate defaults based on what you see in the image.

4. For violation_check.suggestions: The violation_text must be an exact key from the reference data JSON, and sub_violation_text must be one of the items from that key's list.

5. For quick_action_check.suggestions: Must be one of the QuickAction enum values listed above.

6. All enum values MUST match exactly as specified:
   - scale: "zoom-in" | "zoom-out" | "normal" | "land-only"
   - source: "CCTV fixed" | "CCTV recapture" | "Handheld" | "Drone" | "Other"
   - lighting: "Daylight" | "Nightlight" | "Indoor" | "Outdoor" | "Low light" | "Backlight" | "Other"
   - image_quality: "Clear" | "Blurry" | "Motion blur" | "Low quality" | "High quality" | "Other"
   - estimated_risk_category: "low" | "medium" | "high"
   - overall_match_score: OverallMatch enum ("STRONG_MISMATCH", "MISMATCH", "PARTIAL_MATCH", or "MATCH") - automatically converted to integers (0, 25, 50, 100) for post-processing

7. Return ONLY valid JSON. No additional prose, explanations, or text outside the JSON structure.

8. Every field in the schema must be present. Do not omit any fields, even if they are empty lists.

OUTPUT FORMAT:
Return a single JSON object matching the ExtractAndCompareHazard schema structure shown in the documentation above. The object must have this exact structure:

```json
{
  // Image technical properties - analyze the image itself
  "image_properties": {
    "scale": "zoom-in" | "zoom-out" | "normal" | "land-only",  // Scale of the image
    "source": "CCTV fixed" | "CCTV recapture" | "Handheld" | "Drone" | "Other",  // Source of the image
    "lighting": "Daylight" | "Nightlight" | "Indoor" | "Outdoor" | "Low light" | "Backlight" | "Other",  // Lighting of the image
    "image_quality": "Clear" | "Blurry" | "Motion blur" | "Low quality" | "High quality" | "Other"  // Image quality of the image
  },
  
  // Composition - central object and surrounding context
  "composition": {
    "central_object": {  // Main entity that is most dominant and most relevant from a safety perspective, including shape, size, and material details
      "name": "string",  // Name or type of main object (e.g., wire fence panel, ladder with wheels, fuel tank)
      "shape": "string",  // Basic shape description of the object (e.g., rectangular panel, cylinder, multi-level ladder, elongated pipe)
      "material": "string",  // Dominant visible material (e.g., galvanized steel, plastic, wood, concrete, rubber)
      "estimated_size": "string"  // Estimated size or scale of the object (e.g., small/medium/large or 'approximately 2 m x 1 m', 'shoulder height of an adult')
    },
    "surrounding_objects": ["string"],  // List of other objects that provide safety context
    "activities": ["string"],  // List of activities that are visible in the image
    "relationships": ["string"],  // List of relationships between the central object and the surrounding objects
    "area_condition": "string"  // Condition of the area where the central object is located (e.g., closed area, open area, indoor, outdoor, high risk area, low risk area, etc.)
  },
  
  // People and Personal Protective Equipment information
  "people_ppe": {
    "person_count": 0,  // Number of people visible in the image
    "activities": ["string"],  // Brief description of activities/body positions
    "ppe_equipment": {
      "safety_helmet": {
        "detected": true,  // Whether the safety equipment is detected in the image
        "color": "string",  // Color of the safety equipment (e.g., red, blue, green, yellow, etc.)
        "properly_worn": true,  // Whether the safety equipment is properly worn by the person
        "description": "string"  // Description of the safety equipment (e.g., safety helmet, safety glass, reflective vest, etc.)
      },
      "safety_glass": {
        "detected": true,  // Whether the safety equipment is detected in the image
        "color": "string",  // Color of the safety equipment (e.g., red, blue, green, yellow, etc.)
        "properly_worn": true,  // Whether the safety equipment is properly worn by the person
        "description": "string"  // Description of the safety equipment (e.g., safety helmet, safety glass, reflective vest, etc.)
      },
      "reflective_vest": {
        "detected": true,  // Whether the safety equipment is detected in the image
        "color": "string",  // Color of the safety equipment (e.g., red, blue, green, yellow, etc.)
        "properly_worn": true,  // Whether the safety equipment is properly worn by the person
        "description": "string"  // Description of the safety equipment (e.g., safety helmet, safety glass, reflective vest, etc.)
      },
      "gloves": {
        "detected": true,  // Whether the safety equipment is detected in the image
        "color": "string",  // Color of the safety equipment (e.g., red, blue, green, yellow, etc.)
        "properly_worn": true,  // Whether the safety equipment is properly worn by the person
        "description": "string"  // Description of the safety equipment (e.g., safety helmet, safety glass, reflective vest, etc.)
      },
      "safety_boots": {
        "detected": true,  // Whether the safety equipment is detected in the image
        "color": "string",  // Color of the safety equipment (e.g., red, blue, green, yellow, etc.)
        "properly_worn": true,  // Whether the safety equipment is properly worn by the person
        "description": "string"  // Description of the safety equipment (e.g., safety helmet, safety glass, reflective vest, etc.)
      },
      "safety_harness": {
        "detected": true,  // Whether the safety equipment is detected in the image
        "color": "string",  // Color of the safety equipment (e.g., red, blue, green, yellow, etc.)
        "properly_worn": true,  // Whether the safety equipment is properly worn by the person
        "description": "string"  // Description of the safety equipment (e.g., safety helmet, safety glass, reflective vest, etc.)
      },
      "respiratory_mask": {
        "detected": true,  // Whether the safety equipment is detected in the image
        "color": "string",  // Color of the safety equipment (e.g., red, blue, green, yellow, etc.)
        "properly_worn": true,  // Whether the safety equipment is properly worn by the person
        "description": "string"  // Description of the safety equipment (e.g., safety helmet, safety glass, reflective vest, etc.)
      },
      "earplugs": {
        "detected": true,  // Whether the safety equipment is detected in the image
        "color": "string",  // Color of the safety equipment (e.g., red, blue, green, yellow, etc.)
        "properly_worn": true,  // Whether the safety equipment is properly worn by the person
        "description": "string"  // Description of the safety equipment (e.g., safety helmet, safety glass, reflective vest, etc.)
      }
    },
    "people_relationships": ["string"],  // List of relationships between people and surrounding objects
    "hazard_potential": ["string"]  // List of hazard potentials to the people (e.g., falling objects, moving objects)
  },
  
  // Vehicles and heavy equipment units
  "vehicles": [
    {
      "type": "string",  // Type of unit (DT (Dump Truck / Rigid / Articulated), LV (Light Vehicle / pickup / SUV), Excavator, Crane, A2B / Water Truck / Fuel Truck / Service Truck, Dozer, Forklift, etc.)
      "attributes": ["string"],  // Attributes of the vehicle (e.g., open/closed bed, open/closed cab, open/closed body, big headlight, strobe light, buggy whip, etc.)
      "position": "string",  // Relative location/direction of unit in the image (front, back, left, near cliff, etc.)
      "operation_status": "string",  // Operation status of the vehicle (active, inactive, stopped, parked, etc.)
      "inter_unit_distance": "string"  // Estimated relative distance between units (close/medium/far)
    }
  ],
  
  // Traffic control objects
  "traffic_control": ["string"],  // List of traffic control objects (lights, signs, cones, barricades, stoplines)
  
  // Infrastructure elements
  "access_infra": ["string"],  // List of infrastructure elements (bridges, walkways, platforms, ladders, etc.)
  
  // Environment information
  "environment": {
    "composition": "string",  // Main visual elements of the environment (soil, mud, water, pit wall, vegetation)
    "type": "natural" | "artificial" | "mixed",  // Environment category
    "condition": "string",  // Environment condition (dry, wet, dark, dusty, slippery)
    "size": "string"  // Estimated environment scale (small/medium/large)
  },
  
  // Initial interpretation based on image alone (without text descriptions)
  "initial_interpretation": {
    "brief_summary": "string",  // 1-3 sentence summary about the safety situation visible in the image
    "main_hazard_potentials": ["string"],  // List of main hazard potentials that can be inferred from the image
    "supporting_hazard_factors": ["string"],  // Visual factors that worsen or support hazard potential
    "estimated_risk_category": "low" | "medium" | "high"  // Estimated risk level based on the image alone. Select from 'low', 'medium', or 'high'
  },
  
  // Comparison results - comparing image with provided text descriptions
  "comparison_result": {
    // Comparison between image and hazard description
    "description_check": {
      "input_description_text": "string",  // Hazard description text compared with the image (copied as-is from user input)
      "overall_match_score": "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH",  // Combined assessment score (0-100) evaluating both consistency with image and description quality
      "matching_claims": ["string"],  // Parts of claims in the description that are actually visible and consistent with the image
      "non_matching_claims": ["string"],  // Claims in the description that are not visible, contradictory, or not supported by the image
      "additional_image_info": ["string"],  // Important information visible in the image but not mentioned in the description
      "reasoning": "string"  // Reasoning explaining the overall_match_score, including assessment of both consistency and quality aspects
    },
    
    // Comparison between image and violation/sub-violation descriptions
    "violation_check": {
      "input_violation_text": "string",  // Violation description text compared with the image (copied as-is from user input)
      "input_sub_violation_text": "string",  // Sub-violation description text compared with the image (copied as-is from user input)
      "overall_match_score": "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH",  // Global assessment score of violation match with the image (0-100, where 0 is strong mismatch and 100 is strong match)
      "matching_claims": ["string"],  // Parts of claims in the description that are actually visible in the image
      "non_matching_claims": ["string"],  // Claims in the description that are not visible, contradictory, or not supported by the image
      "additional_image_info": ["string"],  // Important information visible in the image but not mentioned in the description
      "suggestions": {
        "violation_text": "string",  // Select a violation key from the provided ketidaksesuaian_data.json. The violation_text must be an exact key from the JSON. Choose the pair that best matches what is visible in the image
        "sub_violation_text": "string"  // Select one sub-violation from the provided ketidaksesuaian_data.json. The sub_violation_text must be one of the items from that key's list. Choose the pair that best matches what is visible in the image
      }
    },
    
    // Comparison between image and quick action description
    "quick_action_check": {
      "input_quick_action": "string",  // Recommended immediate action based on the comparison result (copied as-is from user input)
      "overall_match_score": "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH",  // Global assessment score of quick action match with the image (0-100, where 0 is strong mismatch and 100 is strong match)
      "matching_claims": ["string"],  // Parts of claims in the description that are actually visible in the image
      "non_matching_claims": ["string"],  // Claims in the description that are not visible, contradictory, or not supported by the image
      "additional_image_info": ["string"],  // Important information visible in the image but not mentioned in the description
      "suggestions": "string"  // Provide a corrected version of the quick action description that accurately reflects what is visible in the image. Must be one of the QuickAction enum values (e.g., "Coaching", "STOP Pekerjaan", "Tidak diperlukan intervensi")
    },
    
    // Comparison between image and observation tools description
    "observation_tools_check": {
      "input_observation_tools": "string",  // Observation tools text compared with the image (copied as-is from user input)
      "overall_match_score": "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH",  // Global assessment score of observation tools match with the image (0-100, where 0 is strong mismatch and 100 is strong match)
      "matching_claims": ["string"],  // Parts of claims in the description that are actually visible in the image
      "non_matching_claims": ["string"],  // Claims in the description that are not visible, contradictory, or not supported by the image
      "additional_image_info": ["string"],  // Important information visible in the image but not mentioned in the description
      "suggestions": "string"  // Suggested observation tool from the available enum values. Must be one of the exact values from the observation tools reference data
    },
    
    // Quality assessment of location description
    "location_description_check": {
      "input_location_description": "string",  // Location description text being evaluated (copied as-is from user input)
      "overall_match_score": "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH",  // Quality assessment score of the location description (0-100, where 0 is poor quality and 100 is high quality)
      "reasoning": "string"  // Reasoning explaining the quality score, including assessment of clarity, descriptiveness, and completeness
    }
  },
  
  // Analysis results - automatic scoring and evaluation
  "analysis_result": {
    "field_consistency_analysis": { ... },  // Analysis of field consistency between descriptions and image
    "image_relevance_analysis": { ... },  // Analysis of image quality and relevance
    "description_completeness_analysis": { ... },  // Analysis of description completeness based on 5W1H framework
    "final_score": 0-100  // Final combined score (0-100) based on consistency, image relevance, and description completeness
  }
}
```

**Note:** JSON does not support comments natively. The comments above are for documentation purposes only. In the actual JSON output, remove all comments and use only valid JSON syntax.
```

**Note:** When using this template, make sure to:
- Include the full violation reference data JSON (from the "=== REFERENCE DATA (for violation_check suggestions) ===" section above)
- Replace all placeholder values with actual descriptions or default placeholders
- Ensure the image is provided along with the prompt

