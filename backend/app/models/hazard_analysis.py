"""
Pydantic models for Hazard Analysis (ExtractAndCompareHazard schema).
Based on PROMPT_DOCUMENTATION.md guidelines.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

# Import data loader for reference data
from .data_loader import (
    get_violation_data,
    get_tbc_data,
    get_all_violation_types,
    get_all_tbc_topics,
    QUICK_ACTION_VALUES,
    OBSERVATION_TOOLS_VALUES,
)


# === ENUMS ===

class ImageScale(str, Enum):
    """Image scale enum."""
    ZOOM_IN = "zoom-in"
    ZOOM_OUT = "zoom-out"
    NORMAL = "normal"
    LAND_ONLY = "land-only"


class ImageSource(str, Enum):
    """Image source enum."""
    CCTV_FIXED = "CCTV fixed"
    CCTV_RECAPTURE = "CCTV recapture"
    HANDHELD = "Handheld"
    DRONE = "Drone"
    OTHER = "Other"


class Lighting(str, Enum):
    """Image lighting enum."""
    DAYLIGHT = "Daylight"
    NIGHTLIGHT = "Nightlight"
    INDOOR = "Indoor"
    OUTDOOR = "Outdoor"
    LOW_LIGHT = "Low light"
    BACKLIGHT = "Backlight"
    OTHER = "Other"


class ImageQuality(str, Enum):
    """Image quality enum."""
    CLEAR = "Clear"
    BLURRY = "Blurry"
    MOTION_BLUR = "Motion blur"
    LOW_QUALITY = "Low quality"
    HIGH_QUALITY = "High quality"
    OTHER = "Other"


class EnvironmentType(str, Enum):
    """Environment type enum."""
    NATURAL = "natural"
    ARTIFICIAL = "artificial"
    MIXED = "mixed"


class RiskCategory(str, Enum):
    """Risk category enum."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class OverallMatch(str, Enum):
    """Overall match score enum (converted to integers for post-processing)."""
    STRONG_MISMATCH = "STRONG_MISMATCH"  # 0
    MISMATCH = "MISMATCH"  # 25
    PARTIAL_MATCH = "PARTIAL_MATCH"  # 50
    MATCH = "MATCH"  # 100


class QuickAction(str, Enum):
    """Quick action enum values."""
    NO_QUICK_ACTION = "No quick action description provided"
    PEKERJAAN_DILANJUTKAN = "Pekerjaan dilanjutkan setelah perbaikan langsung."
    STOP_SAMPAI_DIPERBAIKI = "STOP pekerjaan sampai temuan diperbaiki"
    TIDAK_DIPERLUKAN = "Tidak diperlukan intervensi"
    FATIGUE_TEST = "Fatigue Test"
    KOMUNIKASI_2_ARAH = "Komunikasi 2 arah"
    COACHING = "Coaching"
    STOP_PEKERJAAN = "STOP Pekerjaan"
    ATUR_KECEPATAN = "Atur kecepatan dan jarak"
    PARKIR_FATIGUE = "Parkir Fatigue"


class ObservationTools(str, Enum):
    """Observation tools enum values."""
    REAL_TIME_KAMERA = "Real Time - Kamera"
    REAL_TIME_MINING_EYES = "Real Time - Mining Eyes"
    POST_EVENT_DMS = "Post Event - DMS"
    PENGAWASAN_LANGSUNG = "Pengawasan Langsung"
    POST_EVENT_DRONE = "Post Event - Drone"
    REAL_TIME_DMS = "Real Time - DMS"
    POST_EVENT_BEGESIT = "Post Event - BeGesit"
    POST_EVENT_CCTV_SUPPORT = "Post Event - CCTV Support"
    REAL_TIME_CCTV_PORTABLE = "Real Time - CCTV Portable"
    POST_EVENT_MINING_EYES = "Post Event - Mining Eyes"
    REAL_TIME_CCTV_SUPPORT = "Real Time - CCTV Support"
    POST_EVENT_CCTV_PORTABLE = "Post Event - CCTV Portable"
    COACHING_INTERAKSI_LANGSUNG = "Coaching - Interaksi Langsung"
    REAL_TIME_DRONE = "Real Time - Drone"
    REAL_TIME_TEROPONG = "Real Time - Teropong"
    COMPLIANCE_ASSESSMENT = "Compliance Assesment"
    COACHING_PERTEMUAN_VIRTUAL = "Coaching - Pertemuan Virtual"


# === SUB MODELS ===

class ImageProperties(BaseModel):
    """Image properties model."""
    scale: ImageScale = Field(..., description="Scale of the image")
    source: ImageSource = Field(..., description="Source of the image")
    lighting: Lighting = Field(..., description="Lighting of the image")
    image_quality: ImageQuality = Field(..., description="Image quality of the image")


class CentralObject(BaseModel):
    """Central object in the image."""
    name: str = Field(..., description="Name or type of main object")
    shape: str = Field(..., description="Basic shape description of the object")
    material: str = Field(..., description="Dominant visible material")
    estimated_size: str = Field(..., description="Estimated size or scale of the object")


class Composition(BaseModel):
    """Composition of the image."""
    central_object: CentralObject = Field(..., description="Main entity in the image")
    surrounding_objects: List[str] = Field(default_factory=list, description="List of other objects")
    activities: List[str] = Field(default_factory=list, description="List of visible activities")
    relationships: List[str] = Field(default_factory=list, description="Relationships between objects")
    area_condition: str = Field(..., description="Condition of the area")


class PPEEquipmentDetail(BaseModel):
    """PPE equipment detail."""
    detected: bool = Field(..., description="Whether the equipment is detected")
    color: str = Field(..., description="Color of the equipment")
    properly_worn: bool = Field(..., description="Whether properly worn")
    description: str = Field(..., description="Description of the equipment")


class PPEEquipment(BaseModel):
    """PPE equipment for all types."""
    safety_helmet: PPEEquipmentDetail = Field(..., description="Safety helmet")
    safety_glass: PPEEquipmentDetail = Field(..., description="Safety glass")
    reflective_vest: PPEEquipmentDetail = Field(..., description="Reflective vest")
    gloves: PPEEquipmentDetail = Field(..., description="Gloves")
    safety_boots: PPEEquipmentDetail = Field(..., description="Safety boots")
    safety_harness: PPEEquipmentDetail = Field(..., description="Safety harness")
    respiratory_mask: PPEEquipmentDetail = Field(..., description="Respiratory mask")
    earplugs: PPEEquipmentDetail = Field(..., description="Earplugs")


class PeoplePPE(BaseModel):
    """People and PPE information."""
    person_count: int = Field(..., ge=0, description="Number of people visible")
    activities: List[str] = Field(default_factory=list, description="Activities of people")
    ppe_equipment: PPEEquipment = Field(..., description="PPE equipment details")
    people_relationships: List[str] = Field(default_factory=list, description="Relationships between people")
    hazard_potential: List[str] = Field(default_factory=list, description="Hazard potentials to people")


class Vehicle(BaseModel):
    """Vehicle/equipment information."""
    type: str = Field(..., description="Type of unit")
    attributes: List[str] = Field(default_factory=list, description="Attributes of the vehicle")
    position: str = Field(..., description="Relative location of unit")
    operation_status: str = Field(..., description="Operation status")
    inter_unit_distance: str = Field(..., description="Distance between units")


class Environment(BaseModel):
    """Environment information."""
    composition: str = Field(..., description="Main visual elements of environment")
    type: EnvironmentType = Field(..., description="Environment category")
    condition: str = Field(..., description="Environment condition")
    size: str = Field(..., description="Estimated environment scale")


class InitialInterpretation(BaseModel):
    """Initial interpretation based on image alone."""
    brief_summary: str = Field(..., description="1-3 sentence summary")
    main_hazard_potentials: List[str] = Field(default_factory=list, description="Main hazard potentials")
    supporting_hazard_factors: List[str] = Field(default_factory=list, description="Supporting hazard factors")
    estimated_risk_category: RiskCategory = Field(..., description="Estimated risk level")


# === COMPARISON RESULT MODELS ===

class DescriptionCheck(BaseModel):
    """Description check result."""
    input_description_text: str = Field(..., description="Hazard description from input")
    overall_match_score: OverallMatch = Field(..., description="Match score")
    matching_claims: List[str] = Field(default_factory=list, description="Matching claims")
    non_matching_claims: List[str] = Field(default_factory=list, description="Non-matching claims")
    additional_image_info: List[str] = Field(default_factory=list, description="Additional info from image")
    reasoning: str = Field(..., description="Reasoning for the score")


class ViolationSuggestion(BaseModel):
    """Violation suggestion."""
    violation_text: str = Field(..., description="Violation key from reference data")
    sub_violation_text: str = Field(..., description="Sub-violation from reference data")


class ViolationCheck(BaseModel):
    """Violation check result."""
    input_violation_text: str = Field(..., description="Violation description from input")
    input_sub_violation_text: str = Field(..., description="Sub-violation description from input")
    overall_match_score: OverallMatch = Field(..., description="Match score")
    matching_claims: List[str] = Field(default_factory=list, description="Matching claims")
    non_matching_claims: List[str] = Field(default_factory=list, description="Non-matching claims")
    additional_image_info: List[str] = Field(default_factory=list, description="Additional info from image")
    suggestions: ViolationSuggestion = Field(..., description="Suggested violation and sub-violation")


class QuickActionCheck(BaseModel):
    """Quick action check result."""
    input_quick_action: str = Field(..., description="Quick action from input")
    overall_match_score: OverallMatch = Field(..., description="Match score")
    matching_claims: List[str] = Field(default_factory=list, description="Matching claims")
    non_matching_claims: List[str] = Field(default_factory=list, description="Non-matching claims")
    additional_image_info: List[str] = Field(default_factory=list, description="Additional info from image")
    suggestions: str = Field(..., description="Suggested quick action (QuickAction enum value)")


class ObservationToolsCheck(BaseModel):
    """Observation tools check result."""
    input_observation_tools: str = Field(..., description="Observation tools from input")
    overall_match_score: OverallMatch = Field(..., description="Match score")
    matching_claims: List[str] = Field(default_factory=list, description="Matching claims")
    non_matching_claims: List[str] = Field(default_factory=list, description="Non-matching claims")
    additional_image_info: List[str] = Field(default_factory=list, description="Additional info from image")
    suggestions: str = Field(..., description="Suggested observation tool")


class LocationDescriptionCheck(BaseModel):
    """Location description check result."""
    input_location_description: str = Field(..., description="Location description from input")
    overall_match_score: OverallMatch = Field(..., description="Quality score")
    reasoning: str = Field(..., description="Reasoning for the score")


class ComparisonResult(BaseModel):
    """Complete comparison result."""
    description_check: DescriptionCheck = Field(..., description="Hazard description check")
    violation_check: ViolationCheck = Field(..., description="Violation check")
    quick_action_check: QuickActionCheck = Field(..., description="Quick action check")
    observation_tools_check: ObservationToolsCheck = Field(..., description="Observation tools check")
    location_description_check: LocationDescriptionCheck = Field(..., description="Location description check")


# === ANALYSIS RESULT MODELS ===

class ScoreReasoning(BaseModel):
    """Score with reasoning."""
    score: int = Field(..., ge=0, le=100, description="Score (0-100)")
    reasoning: str = Field(..., description="Reasoning for the score")


class OverallScoreBreakdown(BaseModel):
    """Overall score with breakdown."""
    total: int = Field(..., ge=0, le=100, description="Total score")
    break_down: Dict[str, float] = Field(default_factory=dict, description="Score breakdown")


class AnalysisFeedback(BaseModel):
    """Analysis feedback."""
    positive_feedback: List[str] = Field(default_factory=list, description="Positive feedback")
    corrections: List[str] = Field(default_factory=list, description="Corrections needed")


class FieldConsistencyAnalysis(BaseModel):
    """Field consistency analysis."""
    description_check: ScoreReasoning = Field(..., description="Description check score")
    violation_check: ScoreReasoning = Field(..., description="Violation check score")
    quick_action_check: ScoreReasoning = Field(..., description="Quick action check score")
    observation_tools_check: ScoreReasoning = Field(..., description="Observation tools check score")
    location_description_check: ScoreReasoning = Field(..., description="Location description check score")
    overall_score: OverallScoreBreakdown = Field(..., description="Overall consistency score")
    feedback: AnalysisFeedback = Field(..., description="Feedback")


class ImageRelevanceAnalysis(BaseModel):
    """Image relevance analysis."""
    people_score: ScoreReasoning = Field(..., description="People visibility score")
    vehicles_score: ScoreReasoning = Field(..., description="Vehicles visibility score")
    traffic_control_score: ScoreReasoning = Field(..., description="Traffic control visibility score")
    infrastructure_access_score: ScoreReasoning = Field(..., description="Infrastructure visibility score")
    environment_score: ScoreReasoning = Field(..., description="Environment visibility score")
    composition_score: ScoreReasoning = Field(..., description="Composition score")
    overall_score: OverallScoreBreakdown = Field(..., description="Overall image relevance score")
    feedback: AnalysisFeedback = Field(..., description="Feedback")


class DescriptionCompletenessAnalysis(BaseModel):
    """Description completeness analysis (5W1H)."""
    what_score: ScoreReasoning = Field(..., description="What - hazard description")
    who_score: ScoreReasoning = Field(..., description="Who - people information")
    when_score: ScoreReasoning = Field(..., description="When - timestamp")
    where_score: ScoreReasoning = Field(..., description="Where - location")
    why_score: ScoreReasoning = Field(..., description="Why - risk context")
    how_score: ScoreReasoning = Field(..., description="How - condition details")
    overall_score: OverallScoreBreakdown = Field(..., description="Overall completeness score")
    feedback: AnalysisFeedback = Field(..., description="Feedback")


class AnalysisResult(BaseModel):
    """Complete analysis result."""
    field_consistency_analysis: FieldConsistencyAnalysis = Field(..., description="Field consistency analysis")
    image_relevance_analysis: ImageRelevanceAnalysis = Field(..., description="Image relevance analysis")
    description_completeness_analysis: DescriptionCompletenessAnalysis = Field(..., description="Description completeness")
    final_score: int = Field(..., ge=0, le=100, description="Final combined score")


# === MAIN SCHEMA ===

class ExtractAndCompareHazard(BaseModel):
    """
    Complete ExtractAndCompareHazard schema.
    This is the main response schema for hazard analysis.
    """
    # Image technical properties
    image_properties: ImageProperties = Field(..., description="Image properties")
    
    # Composition
    composition: Composition = Field(..., description="Image composition")
    
    # People and PPE
    people_ppe: PeoplePPE = Field(..., description="People and PPE information")
    
    # Vehicles
    vehicles: List[Vehicle] = Field(default_factory=list, description="Vehicles/equipment")
    
    # Traffic control
    traffic_control: List[str] = Field(default_factory=list, description="Traffic control objects")
    
    # Infrastructure
    access_infra: List[str] = Field(default_factory=list, description="Infrastructure elements")
    
    # Environment
    environment: Environment = Field(..., description="Environment information")
    
    # Initial interpretation
    initial_interpretation: InitialInterpretation = Field(..., description="Initial interpretation")
    
    # Comparison result
    comparison_result: ComparisonResult = Field(..., description="Comparison results")
    
    # Analysis result
    analysis_result: AnalysisResult = Field(..., description="Analysis results")

    class Config:
        json_schema_extra = {
            "example": {
                "image_properties": {
                    "scale": "normal",
                    "source": "Handheld",
                    "lighting": "Daylight",
                    "image_quality": "Clear"
                }
            }
        }


# === TBC LABELLING MODELS ===

class TBCLabellingResult(BaseModel):
    """TBC (To Be Concerned) labelling result."""
    topic: Optional[str] = Field(None, description="Matched TBC topic (exact string from reference data)")
    description: Optional[str] = Field(None, description="Matched TBC description (exact string from reference data)")
    reasoning: str = Field(..., description="Explanation of match selection")


# === REFERENCE DATA (loaded from JSON files) ===

def get_violation_reference_data() -> Dict[str, List[str]]:
    """Get violation reference data from ketidaksesuaian_data.json."""
    return get_violation_data()


def get_tbc_reference_data() -> Dict[str, List[str]]:
    """Get TBC reference data from tbc.json."""
    return get_tbc_data()


# For backwards compatibility, expose as module-level variables
# These are now loaded dynamically from JSON files
VIOLATION_REFERENCE_DATA = property(lambda self: get_violation_data())
TBC_REFERENCE_DATA = property(lambda self: get_tbc_data())

# Keep quick action and observation tools as constants (they're not in JSON files)
__all__ = [
    # Enums
    "ImageScale",
    "ImageSource", 
    "Lighting",
    "ImageQuality",
    "EnvironmentType",
    "RiskCategory",
    "OverallMatch",
    "QuickAction",
    "ObservationTools",
    # Models
    "ImageProperties",
    "CentralObject",
    "Composition",
    "PPEEquipmentDetail",
    "PPEEquipment",
    "PeoplePPE",
    "Vehicle",
    "Environment",
    "InitialInterpretation",
    "DescriptionCheck",
    "ViolationSuggestion",
    "ViolationCheck",
    "QuickActionCheck",
    "ObservationToolsCheck",
    "LocationDescriptionCheck",
    "ComparisonResult",
    "ScoreReasoning",
    "OverallScoreBreakdown",
    "AnalysisFeedback",
    "FieldConsistencyAnalysis",
    "ImageRelevanceAnalysis",
    "DescriptionCompletenessAnalysis",
    "AnalysisResult",
    "ExtractAndCompareHazard",
    "TBCLabellingResult",
    # Reference data functions
    "get_violation_reference_data",
    "get_tbc_reference_data",
    # Constants
    "QUICK_ACTION_VALUES",
    "OBSERVATION_TOOLS_VALUES",
]
