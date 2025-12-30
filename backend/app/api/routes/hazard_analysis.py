"""
Hazard Analysis API routes.
Based on PROMPT_DOCUMENTATION.md guidelines.
"""

import json
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from app.models.requests import HazardAnalysisRequest
from app.models.responses import HazardAnalysisResponse, ErrorResponse
from app.models.hazard_analysis import (
    ExtractAndCompareHazard,
    TBCLabellingResult,
    get_violation_reference_data,
    get_tbc_reference_data,
    QUICK_ACTION_VALUES,
    OBSERVATION_TOOLS_VALUES,
)
from app.models.data_loader import get_prompts_data
from app.dependencies import get_logger, get_rag_graph
from app.core.logging.base import BaseLogger
from app.core.rag.graph import RAGGraph

router = APIRouter(prefix="/hazard", tags=["Hazard Analysis"])


def build_hazard_analysis_prompt(
    hazard_description: str,
    violation_description: str,
    sub_violation_description: str,
    quick_action_description: str,
    observation_tools_description: str,
    location_description: str,
) -> str:
    """
    Build the complete hazard analysis prompt based on PROMPT_DOCUMENTATION.md.
    
    Args:
        hazard_description: Hazard description to compare
        violation_description: Violation description to compare
        sub_violation_description: Sub-violation description to compare
        quick_action_description: Quick action description to compare
        observation_tools_description: Observation tools description to compare
        location_description: Location description to evaluate
    
    Returns:
        Complete prompt string
    """
    # Load violation data from JSON file
    violation_reference_data = get_violation_reference_data()
    violation_json = json.dumps(violation_reference_data, indent=2, ensure_ascii=False)
    quick_action_list = "\n".join([f"  {i+1}. \"{v}\"" for i, v in enumerate(QUICK_ACTION_VALUES)])
    observation_tools_list = "\n".join([f"  {i+1}. \"{v}\"" for i, v in enumerate(OBSERVATION_TOOLS_VALUES)])
    
    # Complete JSON schema example
    json_schema_example = '''{
  "image_properties": {
    "scale": "normal",
    "source": "Handheld",
    "lighting": "Daylight",
    "image_quality": "Clear"
  },
  "composition": {
    "central_object": {
      "name": "Excavator",
      "shape": "Heavy construction vehicle",
      "material": "Metal",
      "estimated_size": "Large - approximately 10m length"
    },
    "surrounding_objects": ["Traffic cones", "Construction barriers"],
    "activities": ["Excavation work"],
    "relationships": ["Excavator positioned near workers"],
    "area_condition": "Construction site with loose soil"
  },
  "people_ppe": {
    "person_count": 2,
    "activities": ["Supervision", "Operating machinery"],
    "ppe_equipment": {
      "safety_helmet": {"detected": true, "color": "Yellow", "properly_worn": true, "description": "Hard hat visible on head"},
      "safety_glass": {"detected": false, "color": "N/A", "properly_worn": false, "description": "Not visible"},
      "reflective_vest": {"detected": true, "color": "Orange", "properly_worn": true, "description": "High-visibility vest worn"},
      "gloves": {"detected": false, "color": "N/A", "properly_worn": false, "description": "Not visible"},
      "safety_boots": {"detected": false, "color": "N/A", "properly_worn": false, "description": "Not visible in image"},
      "safety_harness": {"detected": false, "color": "N/A", "properly_worn": false, "description": "Not required for this activity"},
      "respiratory_mask": {"detected": false, "color": "N/A", "properly_worn": false, "description": "Not visible"},
      "earplugs": {"detected": false, "color": "N/A", "properly_worn": false, "description": "Not visible"}
    },
    "people_relationships": ["Workers in close proximity to each other"],
    "hazard_potential": ["Proximity to moving equipment"]
  },
  "vehicles": [
    {
      "type": "Excavator",
      "attributes": ["Yellow color", "CAT brand", "Bucket attachment"],
      "position": "Center of work area",
      "operation_status": "Operating",
      "inter_unit_distance": "5 meters from nearest worker"
    }
  ],
  "traffic_control": ["Traffic cones visible at perimeter", "Warning signs posted"],
  "access_infra": ["Access road visible", "No barriers obstructing entry"],
  "environment": {
    "composition": "Open pit mining area with exposed soil",
    "type": "artificial",
    "condition": "Dry, dusty conditions",
    "size": "Large open area approximately 50x100 meters"
  },
  "initial_interpretation": {
    "brief_summary": "Workers are operating near an excavator in a mining pit. Some PPE is visible but proximity to equipment is a concern.",
    "main_hazard_potentials": ["Struck-by hazard from excavator", "Worker proximity to moving equipment"],
    "supporting_hazard_factors": ["Dusty conditions reducing visibility", "No dedicated spotter visible"],
    "estimated_risk_category": "medium"
  },
  "comparison_result": {
    "description_check": {
      "input_description_text": "Operator berdiri terlalu dekat dengan excavator",
      "overall_match_score": "MATCH",
      "matching_claims": ["Workers are positioned close to excavator"],
      "non_matching_claims": [],
      "additional_image_info": ["Two workers visible, not just one"],
      "reasoning": "The description accurately reflects what is visible in the image."
    },
    "violation_check": {
      "input_violation_text": "Pengawasan",
      "input_sub_violation_text": "Tidak ada pengawas",
      "overall_match_score": "PARTIAL_MATCH",
      "matching_claims": ["Supervision activity visible"],
      "non_matching_claims": ["A supervisor appears to be present"],
      "additional_image_info": ["One person appears to be in supervisory role"],
      "suggestions": {
        "violation_text": "Pengawasan",
        "sub_violation_text": "Tidak ada pengawas"
      }
    },
    "quick_action_check": {
      "input_quick_action": "Coaching",
      "overall_match_score": "MATCH",
      "matching_claims": ["Coaching would be appropriate for this situation"],
      "non_matching_claims": [],
      "additional_image_info": [],
      "suggestions": "Coaching"
    },
    "observation_tools_check": {
      "input_observation_tools": "Real Time - Kamera",
      "overall_match_score": "MATCH",
      "matching_claims": ["Image appears to be from a camera"],
      "non_matching_claims": [],
      "additional_image_info": [],
      "suggestions": "Real Time - Kamera"
    },
    "location_description_check": {
      "input_location_description": "Pit Alpha",
      "overall_match_score": "PARTIAL_MATCH",
      "reasoning": "Location appears to be a mining pit but specific identification as Pit Alpha cannot be confirmed from image alone."
    }
  },
  "analysis_result": {
    "field_consistency_analysis": {
      "description_check": {"score": 85, "reasoning": "Description aligns well with image content"},
      "violation_check": {"score": 60, "reasoning": "Partial match due to visible supervisor"},
      "quick_action_check": {"score": 90, "reasoning": "Coaching is appropriate action"},
      "observation_tools_check": {"score": 95, "reasoning": "Camera observation confirmed"},
      "location_description_check": {"score": 50, "reasoning": "Cannot verify specific location from image"},
      "overall_score": {"total": 76, "break_down": {"description": 0.25, "violation": 0.25, "quick_action": 0.20, "observation_tools": 0.15, "location": 0.15}},
      "feedback": {"positive_feedback": ["Clear hazard identification"], "corrections": ["Verify if supervisor was actually present"]}
    },
    "image_relevance_analysis": {
      "people_score": {"score": 80, "reasoning": "People clearly visible with some PPE details"},
      "vehicles_score": {"score": 90, "reasoning": "Excavator clearly visible and identifiable"},
      "traffic_control_score": {"score": 70, "reasoning": "Some traffic control visible"},
      "infrastructure_access_score": {"score": 60, "reasoning": "Limited infrastructure visible"},
      "environment_score": {"score": 85, "reasoning": "Environment clearly captured"},
      "composition_score": {"score": 80, "reasoning": "Good overall composition"},
      "overall_score": {"total": 78, "break_down": {"people": 0.20, "vehicles": 0.20, "traffic_control": 0.15, "infrastructure": 0.15, "environment": 0.15, "composition": 0.15}},
      "feedback": {"positive_feedback": ["Clear image quality", "Good framing"], "corrections": ["Could include wider angle for context"]}
    },
    "description_completeness_analysis": {
      "what_score": {"score": 85, "reasoning": "Hazard clearly described"},
      "who_score": {"score": 70, "reasoning": "Person mentioned but details limited"},
      "when_score": {"score": 40, "reasoning": "No timestamp information provided"},
      "where_score": {"score": 60, "reasoning": "General location provided"},
      "why_score": {"score": 75, "reasoning": "Risk context is implied"},
      "how_score": {"score": 65, "reasoning": "Condition details partially provided"},
      "overall_score": {"total": 66, "break_down": {"what": 0.20, "who": 0.15, "when": 0.15, "where": 0.20, "why": 0.15, "how": 0.15}},
      "feedback": {"positive_feedback": ["Good hazard description"], "corrections": ["Add timestamp and more specific location"]}
    },
    "final_score": 73
  }
}'''
    
    prompt = f"""=== TASK 1: VISUAL EXTRACTION ===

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
```json
{violation_json}
```

=== REFERENCE DATA (for quick_action_check suggestions) ===
Available QuickAction values:
{quick_action_list}

=== REFERENCE DATA (for observation_tools_check suggestions) ===
Available ObservationTools values:
{observation_tools_list}

IMPORTANT: You MUST always select from the above list. Do NOT use "Other" or any value not listed above. If none of the options perfectly match, select the closest match from the available list.

=== REQUIRED JSON SCHEMA ===

You MUST return a JSON object that EXACTLY matches this structure. Every field shown below is required:

```json
{json_schema_example}
```

=== CRITICAL REQUIREMENTS ===

1. Follow the EXACT structure shown above. Do not modify field names or nest objects differently.

2. All fields are REQUIRED. Do not omit any field.

3. ENUM VALUES (must be exactly one of these):
   - scale: "zoom-in" | "zoom-out" | "normal" | "land-only"
   - source: "CCTV fixed" | "CCTV recapture" | "Handheld" | "Drone" | "Other"
   - lighting: "Daylight" | "Nightlight" | "Indoor" | "Outdoor" | "Low light" | "Backlight" | "Other"
   - image_quality: "Clear" | "Blurry" | "Motion blur" | "Low quality" | "High quality" | "Other"
   - type (environment): "natural" | "artificial" | "mixed"
   - estimated_risk_category: "low" | "medium" | "high"
   - overall_match_score: "STRONG_MISMATCH" | "MISMATCH" | "PARTIAL_MATCH" | "MATCH"

4. For violation_check.suggestions: Must contain BOTH violation_text (key from reference data) AND sub_violation_text (value from that key's list).

5. For quick_action_check.suggestions: Must be a STRING (one of the QuickAction values listed above).

6. For observation_tools_check.suggestions: Must be a STRING (one of the ObservationTools values listed above).

7. vehicles, traffic_control, and access_infra must be LISTS (arrays). Use empty arrays [] if none visible.

8. Return ONLY valid JSON. No explanations, markdown code blocks, or text outside the JSON structure.

OUTPUT: Return the JSON object now, starting with {{ and ending with }}."""

    return prompt


def parse_llm_response(response: str) -> dict:
    """
    Parse the LLM response to extract JSON.
    
    Args:
        response: Raw LLM response string
    
    Returns:
        Parsed JSON dictionary
    """
    # Try to find JSON in the response
    response = response.strip()
    
    # If response starts with ```json, extract the JSON block
    if response.startswith("```json"):
        response = response[7:]
    elif response.startswith("```"):
        response = response[3:]
    
    if response.endswith("```"):
        response = response[:-3]
    
    response = response.strip()
    
    # Try to parse the JSON
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        # Try to find JSON object in the response
        start_idx = response.find("{")
        end_idx = response.rfind("}") + 1
        
        if start_idx != -1 and end_idx > start_idx:
            json_str = response[start_idx:end_idx]
            return json.loads(json_str)
        
        raise ValueError("Could not extract valid JSON from response")


@router.post(
    "/analyze",
    response_model=HazardAnalysisResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Analyze Hazard Image",
    description="Analyze an image for safety hazards and compare with provided descriptions"
)
async def analyze_hazard(
    request: HazardAnalysisRequest,
    logger: BaseLogger = Depends(get_logger),
    rag_graph: RAGGraph = Depends(get_rag_graph),
) -> HazardAnalysisResponse:
    """
    Analyze an image for safety hazards following the ExtractAndCompareHazard schema.
    
    The system will:
    1. Extract visual information from the image (TASK 1)
    2. Compare with provided descriptions (TASK 2)
    3. Return structured analysis following Pydantic schema validation
    
    Args:
        request: Hazard analysis request with image and descriptions
    
    Returns:
        HazardAnalysisResponse with structured analysis
    """
    logger.info(f"Hazard analysis requested for {len(request.image_urls)} image(s)")
    
    try:
        # Build the prompt
        prompt = build_hazard_analysis_prompt(
            hazard_description=request.hazard_description,
            violation_description=request.violation_description,
            sub_violation_description=request.sub_violation_description,
            quick_action_description=request.quick_action_description,
            observation_tools_description=request.observation_tools_description,
            location_description=request.location_description,
        )
        
        # Analyze image with the prompt
        result = await rag_graph.analyze_image(
            prompt=prompt,
            image_urls=request.image_urls,
        )
        
        if result.get("error"):
            logger.error(f"Hazard analysis failed: {result['error']}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result["error"],
            )
        
        raw_response = result.get("analysis")
        
        if not raw_response:
            logger.error("No analysis result returned from LLM")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="No analysis result returned from LLM",
            )
        
        # Parse and validate the response
        try:
            parsed_data = parse_llm_response(raw_response)
            analysis = ExtractAndCompareHazard.model_validate(parsed_data)
            
            logger.info("Hazard analysis completed successfully with valid schema")
            
            return HazardAnalysisResponse(
                success=True,
                message="Hazard analysis completed",
                analysis=analysis,
                raw_response=None,  # Don't expose raw response on success
            )
            
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"Failed to parse LLM response as JSON: {e}")
            return HazardAnalysisResponse(
                success=False,
                message=f"Failed to parse response as JSON: {str(e)}",
                analysis=None,
                raw_response=raw_response,
            )
        except Exception as e:
            logger.warning(f"Response validation failed: {e}")
            return HazardAnalysisResponse(
                success=False,
                message=f"Response validation failed: {str(e)}",
                analysis=None,
                raw_response=raw_response,
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Unexpected error in hazard analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


def build_tbc_labelling_prompt(
    hazard_description: str,
    violation_description: str,
    sub_violation_description: str,
    initial_interpretation: dict,
) -> str:
    """
    Build the TBC labelling prompt based on PROMPT_DOCUMENTATION.md tbc_labelling section.
    
    Args:
        hazard_description: Hazard description from input
        violation_description: Violation description from input
        sub_violation_description: Sub-violation description from input
        initial_interpretation: Initial interpretation from extraction results
    
    Returns:
        Complete prompt for TBC labelling
    """
    # Load prompts from JSON (using already imported function)
    prompts = get_prompts_data()
    tbc_prompt_config = prompts.get("tbc_labelling", {})
    
    role = tbc_prompt_config.get("role", "You are a safety expert analyzing images and extraction results to match them with TBC categories.")
    guidelines = tbc_prompt_config.get("guidelines", [])
    
    # Get TBC reference data
    tbc_data = get_tbc_reference_data()
    tbc_json = json.dumps(tbc_data, ensure_ascii=False, indent=2)
    
    # Format initial interpretation
    initial_interp_str = json.dumps(initial_interpretation, ensure_ascii=False, indent=2)
    
    prompt = f"""{role}

=== GUIDELINES ===
{chr(10).join(f'- {g}' for g in guidelines[:15])}

=== INPUT DATA ===
Hazard Description: "{hazard_description}"
Violation Description: "{violation_description}"
Sub-violation Description: "{sub_violation_description}"

=== EXTRACTION RESULTS ===
Initial Interpretation:
{initial_interp_str}

=== TBC REFERENCE DATA ===
Available TBC topics and descriptions (you MUST select EXACT strings from this data):
```json
{tbc_json}
```

=== REQUIRED OUTPUT SCHEMA ===
You MUST return a JSON object with this exact structure:
{{
    "topic": "<string from TBC topic keys OR null if no match>",
    "description": "<string from topic's description list OR null if no match>",
    "reasoning": "<explanation of why this topic and description were selected>"
}}

=== CRITICAL REQUIREMENTS ===
1. topic MUST be an EXACT string from the top-level keys in the TBC reference data (e.g., "Deviasi penggunaan APD")
2. description MUST be an EXACT string from the selected topic's description list
3. NEVER copy violation_description or sub_violation_description as topic or description
4. Return null for topic and description if no appropriate match exists
5. Return ONLY valid JSON, no markdown or explanations

OUTPUT: Return the JSON object now, starting with {{ and ending with }}."""

    return prompt


@router.post(
    "/tbc-label",
    response_model=dict,
    summary="TBC Labelling",
    description="Match hazard with TBC (To Be Concerned) categories based on extraction results"
)
async def tbc_labelling(
    request: HazardAnalysisRequest,
    logger: BaseLogger = Depends(get_logger),
    rag_graph: RAGGraph = Depends(get_rag_graph),
) -> dict:
    """
    Match hazard analysis with TBC (To Be Concerned) categories.
    
    This endpoint uses the hazard description and extraction results to find
    the best matching TBC category from the reference data.
    
    Args:
        request: Hazard analysis request with image and descriptions
        logger: Logger instance
        rag_graph: RAG graph for LLM access
    
    Returns:
        TBC labelling result with topic, description, and reasoning
    """
    try:
        logger.info("Starting TBC labelling")
        
        # First, run the extraction to get initial interpretation
        # Build extraction prompt
        extraction_prompt = build_hazard_analysis_prompt(
            hazard_description=request.hazard_description,
            violation_description=request.violation_description,
            sub_violation_description=request.sub_violation_description,
            quick_action_description=request.quick_action_description,
            observation_tools_description=request.observation_tools_description,
            location_description=request.location_description,
        )
        
        # Run extraction with image
        extraction_response = await rag_graph.llm_provider.generate_with_images(
            prompt=extraction_prompt,
            image_urls=request.image_urls,
        )
        
        # Parse extraction results
        extraction_data = {}
        initial_interpretation = {}
        try:
            extraction_data = parse_llm_response(extraction_response)
            initial_interpretation = extraction_data.get("initial_interpretation", {})
        except Exception as e:
            logger.warning(f"Failed to parse extraction results: {e}")
            initial_interpretation = {
                "brief_summary": "Extraction failed",
                "main_hazard_potentials": [],
                "supporting_hazard_factors": [],
                "estimated_risk_category": "medium"
            }
        
        # Build TBC labelling prompt
        tbc_prompt = build_tbc_labelling_prompt(
            hazard_description=request.hazard_description,
            violation_description=request.violation_description,
            sub_violation_description=request.sub_violation_description,
            initial_interpretation=initial_interpretation,
        )
        
        # Run TBC labelling (text-only, no image needed for this step)
        raw_response = await rag_graph.llm_provider.generate(tbc_prompt)
        
        if not raw_response:
            logger.error("No TBC labelling result returned from LLM")
            return {
                "success": False,
                "message": "No TBC labelling result returned from LLM",
                "tbc_result": None,
                "extraction_summary": initial_interpretation,
            }
        
        # Parse and validate TBC result
        try:
            parsed_data = parse_llm_response(raw_response)
            tbc_result = TBCLabellingResult.model_validate(parsed_data)
            
            logger.info(f"TBC labelling completed: topic={tbc_result.topic}, description={tbc_result.description}")
            
            return {
                "success": True,
                "message": "TBC labelling completed",
                "tbc_result": tbc_result.model_dump(),
                "extraction_summary": initial_interpretation,
            }
            
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"Failed to parse TBC response as JSON: {e}")
            return {
                "success": False,
                "message": f"Failed to parse response as JSON: {str(e)}",
                "tbc_result": None,
                "raw_response": raw_response,
                "extraction_summary": initial_interpretation,
            }
            
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Unexpected error in TBC labelling: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get(
    "/reference-data",
    summary="Get Reference Data",
    description="Get the reference data for violation, quick action, observation tools, and TBC categories"
)
async def get_reference_data() -> dict:
    """
    Get reference data for dropdown selections in the UI.
    
    Returns:
        Dictionary containing all reference data including:
        - violations: From ketidaksesuaian_data.json
        - tbc: From tbc.json (To Be Concerned categories)
        - quick_actions: Quick action values
        - observation_tools: Observation tools values
    """
    return {
        "violations": get_violation_reference_data(),
        "tbc": get_tbc_reference_data(),
        "quick_actions": QUICK_ACTION_VALUES,
        "observation_tools": OBSERVATION_TOOLS_VALUES,
    }


@router.get(
    "/tbc-categories",
    summary="Get TBC Categories",
    description="Get TBC (To Be Concerned) categories and descriptions from tbc.json"
)
async def get_tbc_categories() -> dict:
    """
    Get TBC (To Be Concerned) reference data for safety categorization.
    
    TBC categories are more detailed safety concern categories that can be 
    matched to hazard observations. Each category has multiple descriptions
    that represent specific safety concerns.
    
    Returns:
        Dictionary mapping TBC topics to their descriptions
    """
    return get_tbc_reference_data()


@router.get(
    "/violations",
    summary="Get Violation Types",
    description="Get violation types and sub-violations from ketidaksesuaian_data.json"
)
async def get_violations() -> dict:
    """
    Get violation reference data for safety reporting.
    
    Returns:
        Dictionary mapping violation types to their sub-violations
    """
    return get_violation_reference_data()


# === HAZARD LABELING ENDPOINTS (Benchmark Format) ===

def build_hazard_labeling_prompt(hazard_description: Optional[str] = None) -> str:
    """
    Build prompt for hazard labeling that outputs in benchmark format.
    
    The output format matches the CSV benchmark:
    {
        "topic": "Deviasi penggunaan APD",
        "description": "Tidak menggunakan APD yang sesuai / benar / layak",
        "reasoning": "..."
    }
    """
    tbc_data = get_tbc_reference_data()
    tbc_json = json.dumps(tbc_data, indent=2, ensure_ascii=False)
    
    hazard_context = ""
    if hazard_description:
        hazard_context = f"""
HAZARD DESCRIPTION FROM ORIGINAL DATA:
{hazard_description}

Use this description as additional context when analyzing the image and selecting the appropriate TBC category.
"""
    
    prompt = f"""You are a safety expert analyzing images for hazard identification and labeling.

=== TASK 1: VISUAL EXTRACTION ===

Analyze the image and extract the following information in JSON format:

{{
    "image_properties": {{
        "scale": "normal|zoom-in|zoom-out|land-only",
        "source": "CCTV fixed|CCTV recapture|Handheld|Drone|Other",
        "lighting": "Daylight|Nightlight|Indoor|Outdoor|Low light|Backlight|Other",
        "image_quality": "Clear|Blurry|Motion blur|Low quality|High quality|Other"
    }},
    "composition": {{
        "central_object": {{"name": "...", "shape": "...", "material": "...", "estimated_size": "..."}},
        "surrounding_objects": ["..."],
        "activities": ["..."],
        "relationships": ["..."],
        "area_condition": "..."
    }},
    "people_ppe": {{
        "person_count": 0,
        "activities": ["..."],
        "ppe_equipment": {{
            "safety_helmet": {{"detected": true/false, "color": "...", "properly_worn": true/false, "description": "..."}},
            "safety_glass": {{"detected": true/false, "color": "...", "properly_worn": true/false, "description": "..."}},
            "reflective_vest": {{"detected": true/false, "color": "...", "properly_worn": true/false, "description": "..."}},
            "gloves": {{"detected": true/false, "color": "...", "properly_worn": true/false, "description": "..."}},
            "safety_boots": {{"detected": true/false, "color": "...", "properly_worn": true/false, "description": "..."}},
            "safety_harness": {{"detected": true/false, "color": "...", "properly_worn": true/false, "description": "..."}},
            "respiratory_mask": {{"detected": true/false, "color": "...", "properly_worn": true/false, "description": "..."}},
            "earplugs": {{"detected": true/false, "color": "...", "properly_worn": true/false, "description": "..."}}
        }},
        "people_relationships": ["..."],
        "hazard_potential": ["..."]
    }},
    "vehicles": [
        {{"type": "...", "attributes": ["..."], "position": "...", "operation_status": "...", "inter_unit_distance": "..."}}
    ],
    "traffic_control": ["..."],
    "access_infra": ["..."],
    "environment": {{
        "composition": "...",
        "type": "natural|artificial|mixed",
        "condition": "...",
        "size": "..."
    }},
    "initial_interpretation": {{
        "brief_summary": "...",
        "main_hazard_potentials": ["..."],
        "supporting_hazard_factors": ["..."],
        "estimated_risk_category": "low|medium|high"
    }}
}}

=== TASK 2: TBC LABELING ===
{hazard_context}
Based on your visual extraction, select the most appropriate TBC (To Be Concerned) category from the following reference data:

{tbc_json}

=== IMPORTANT: EXACT CATEGORY MATCHING ===

You MUST select ONLY from the categories and descriptions listed above. Here are the valid topic names you can use:
- "Deviasi pengoperasian kendaraan/unit"
- "Deviasi penggunaan APD"
- "Geotech & Hydrology"
- "Posisi pekerja pada area tidak aman / pekerjaan tidak sesuai prosedur"
- "Deviasi loading / dumping"
- "Tidak terdapat pengawas / pengawas tidak memadai"
- "LOTO"
- "Deviasi road management"
- "Kesesuaian dokumen kerja"
- "Tools tidak standard / penggunaan tools tidak tepat"
- "Bahaya elektrikal"
- "Bahaya biologis"
- "Aktivitas drill and blast"
- "Technology"

=== OUTPUT FORMAT ===

Return your response as a JSON object with exactly TWO top-level keys:

1. "extraction" - containing the full visual extraction result
2. "label" - containing the TBC label in this exact format:
   {{
       "topic": "<EXACT TBC topic name from the list above>",
       "description": "<EXACT sub-description from the reference data that best matches>",
       "reasoning": "<Detailed explanation in Indonesian of why this label was chosen based on the extraction>"
   }}

CRITICAL RULES:
- The "topic" MUST be EXACTLY one of the 14 topic names listed above (copy exactly, including Indonesian characters).
- The "description" MUST be EXACTLY one of the sub-items under that topic from the reference data.
- The "reasoning" should be in Indonesian and explain how the visual extraction supports this label choice.

Return ONLY valid JSON, no markdown code blocks."""

    return prompt


def parse_labeling_response(raw_response: str) -> tuple:
    """
    Parse the labeling response into extraction and label components.
    
    Returns:
        Tuple of (extraction_dict, label_dict)
    """
    # Remove markdown code blocks if present
    if "```json" in raw_response:
        start = raw_response.find("```json") + 7
        end = raw_response.find("```", start)
        raw_response = raw_response[start:end].strip()
    elif "```" in raw_response:
        start = raw_response.find("```") + 3
        end = raw_response.find("```", start)
        raw_response = raw_response[start:end].strip()
    
    parsed = json.loads(raw_response)
    
    extraction = parsed.get("extraction", {})
    label = parsed.get("label", {})
    
    return extraction, label


@router.post(
    "/label",
    summary="Label Hazard Image (Benchmark Format)",
    description="Analyze an image and return hazard label in benchmark CSV format"
)
async def label_hazard(
    request: dict,
    logger: BaseLogger = Depends(get_logger),
    rag_graph: RAGGraph = Depends(get_rag_graph),
) -> dict:
    """
    Label a hazard image and return results in benchmark format.
    
    Input:
        - image_url: Image URL or base64 encoded image
        - hazard_description: Optional hazard description for context
        - site: Optional site name
    
    Output format matches benchmark CSV columns:
        - extraction_result: Full JSON extraction
        - result_markdown_openai: {"topic": "...", "description": "...", "reasoning": "..."}
    """
    image_url = request.get("image_url")
    hazard_description = request.get("hazard_description")
    site = request.get("site")
    
    if not image_url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="image_url is required"
        )
    
    logger.info(f"Hazard labeling requested for site: {site}")
    
    try:
        # Build the labeling prompt
        prompt = build_hazard_labeling_prompt(hazard_description)
        
        # Analyze image
        result = await rag_graph.analyze_image(
            prompt=prompt,
            image_urls=[image_url],
        )
        
        if result.get("error"):
            logger.error(f"Hazard labeling failed: {result['error']}")
            return {
                "success": False,
                "message": result["error"],
                "extraction_result": None,
                "result_markdown_openai": None
            }
        
        raw_response = result.get("analysis", "")
        
        try:
            extraction, label = parse_labeling_response(raw_response)
            
            return {
                "success": True,
                "message": "Hazard labeled successfully",
                "extraction_result": extraction,
                "result_markdown_openai": label,
                "raw_response": raw_response
            }
            
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"Failed to parse labeling response: {e}")
            return {
                "success": False,
                "message": f"Failed to parse response: {str(e)}",
                "extraction_result": None,
                "result_markdown_openai": None,
                "raw_response": raw_response
            }
            
    except Exception as e:
        logger.exception(f"Unexpected error in hazard labeling: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post(
    "/label/batch",
    summary="Batch Label Hazard Images",
    description="Process multiple images and return labels in benchmark format"
)
async def batch_label_hazards(
    request: dict,
    logger: BaseLogger = Depends(get_logger),
    rag_graph: RAGGraph = Depends(get_rag_graph),
) -> dict:
    """
    Batch process multiple hazard images for labeling.
    
    Input:
        items: List of objects with:
            - image_url: Image URL or base64 encoded image
            - hazard_description: Optional hazard description
            - site: Optional site name
            - tasklist: Optional tasklist ID
            - kategori_tbc: Optional original TBC category for comparison
    
    Output:
        List of results matching benchmark CSV format
    """
    items = request.get("items", [])
    
    if not items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="items list is required"
        )
    
    logger.info(f"Batch hazard labeling requested for {len(items)} items")
    
    results = []
    successful = 0
    failed = 0
    
    for idx, item in enumerate(items):
        image_url = item.get("image_url")
        hazard_description = item.get("hazard_description") or item.get("deskripsi")
        site = item.get("site")
        tasklist = item.get("tasklist")
        original_kategori_tbc = item.get("kategori_tbc")
        
        if not image_url:
            results.append({
                "row_index": idx,
                "site": site,
                "tasklist": tasklist,
                "original_kategori_tbc": original_kategori_tbc,
                "original_deskripsi": hazard_description,
                "extraction_result": None,
                "result_markdown_openai": None,
                "error": "No image_url provided"
            })
            failed += 1
            continue
        
        try:
            prompt = build_hazard_labeling_prompt(hazard_description)
            
            result = await rag_graph.analyze_image(
                prompt=prompt,
                image_urls=[image_url],
            )
            
            if result.get("error"):
                results.append({
                    "row_index": idx,
                    "site": site,
                    "tasklist": tasklist,
                    "original_kategori_tbc": original_kategori_tbc,
                    "original_deskripsi": hazard_description,
                    "extraction_result": None,
                    "result_markdown_openai": None,
                    "error": result["error"]
                })
                failed += 1
                continue
            
            raw_response = result.get("analysis", "")
            
            try:
                extraction, label = parse_labeling_response(raw_response)
                
                results.append({
                    "row_index": idx,
                    "site": site,
                    "tasklist": tasklist,
                    "original_kategori_tbc": original_kategori_tbc,
                    "original_deskripsi": hazard_description,
                    "extraction_result": json.dumps(extraction, ensure_ascii=False),
                    "result_markdown_openai": label,
                    "error": None
                })
                successful += 1
                
            except (json.JSONDecodeError, ValueError) as e:
                results.append({
                    "row_index": idx,
                    "site": site,
                    "tasklist": tasklist,
                    "original_kategori_tbc": original_kategori_tbc,
                    "original_deskripsi": hazard_description,
                    "extraction_result": None,
                    "result_markdown_openai": None,
                    "error": f"Parse error: {str(e)}",
                    "raw_response": raw_response
                })
                failed += 1
                
        except Exception as e:
            logger.exception(f"Error processing item {idx}: {e}")
            results.append({
                "row_index": idx,
                "site": site,
                "tasklist": tasklist,
                "original_kategori_tbc": original_kategori_tbc,
                "original_deskripsi": hazard_description,
                "extraction_result": None,
                "result_markdown_openai": None,
                "error": str(e)
            })
            failed += 1
    
    return {
        "success": True,
        "message": f"Processed {len(items)} items: {successful} successful, {failed} failed",
        "results": results,
        "total_processed": len(items),
        "successful": successful,
        "failed": failed
    }
