import logging
import json
import math
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class FertilizerRecommendation:
    """Detailed fertilizer recommendation"""
    fertilizer_type: str
    nutrient_composition: Dict[str, float]  # N, P, K, micronutrients
    application_rate: float  # kg/hectare or lbs/acre
    application_method: str
    timing: List[str]
    cost_estimate: float
    expected_improvement: Dict[str, str]
    application_instructions: List[str]
    safety_precautions: List[str]

@dataclass
class NutrientDeficiency:
    """Nutrient deficiency analysis"""
    nutrient: str
    current_level: float
    optimal_level: float
    severity: str  # low, moderate, severe
    symptoms: List[str]
    correction_needed: float

@dataclass
class SoilAmendmentPlan:
    """Comprehensive soil amendment plan"""
    ph_adjustment: Dict
    organic_matter_plan: Dict
    drainage_recommendations: List[str]
    total_cost_estimate: float
    implementation_timeline: Dict[str, List[str]]

class FertilizerRecommendationService:
    """
    Comprehensive fertilizer and soil amendment recommendation service
    """
    
    def __init__(self):
        self.fertilizer_database = self._load_fertilizer_database()
        self.crop_nutrient_requirements = self._load_crop_nutrient_requirements()
        self.regional_pricing = self._load_regional_pricing()
        
    def get_comprehensive_fertilizer_plan(
        self, 
        soil_data: Dict, 
        crop_type: str, 
        field_size: float,  # hectares
        location_data: Dict = None,
        budget_constraints: Dict = None
    ) -> Dict:
        """
        Generate comprehensive fertilizer and soil amendment plan
        """
        try:
            # Analyze current soil condition
            deficiencies = self._analyze_nutrient_deficiencies(soil_data, crop_type)
            
            # Generate fertilizer recommendations
            fertilizer_recs = self._generate_fertilizer_recommendations(
                soil_data, crop_type, deficiencies, field_size
            )
            
            # Create soil amendment plan
            amendment_plan = self._create_soil_amendment_plan(
                soil_data, crop_type, field_size
            )
            
            # Generate application schedule
            schedule = self._create_application_schedule(
                fertilizer_recs, crop_type, location_data
            )
            
            # Calculate costs
            cost_analysis = self._calculate_cost_analysis(
                fertilizer_recs, amendment_plan, field_size, location_data
            )
            
            # Apply budget constraints if provided
            if budget_constraints:
                fertilizer_recs, amendment_plan = self._apply_budget_constraints(
                    fertilizer_recs, amendment_plan, budget_constraints
                )
            
            return {
                'soil_analysis_summary': self._summarize_soil_condition(soil_data),
                'nutrient_deficiencies': [asdict(d) for d in deficiencies],
                'fertilizer_recommendations': [asdict(f) for f in fertilizer_recs],
                'soil_amendment_plan': asdict(amendment_plan),
                'application_schedule': schedule,
                'cost_analysis': cost_analysis,
                'environmental_considerations': self._get_environmental_guidelines(location_data),
                'monitoring_plan': self._create_monitoring_plan(crop_type),
                'expected_outcomes': self._predict_outcomes(soil_data, fertilizer_recs, crop_type)
            }
            
        except Exception as e:
            logger.error(f"Error generating fertilizer plan: {e}")
            return self._get_fallback_fertilizer_plan(crop_type, field_size)
    
    def analyze_specific_nutrient(
        self, 
        nutrient: str, 
        soil_data: Dict, 
        crop_type: str
    ) -> Dict:
        """
        Detailed analysis of a specific nutrient
        """
        try:
            current_level = soil_data.get(nutrient.lower(), 0)
            crop_requirements = self.crop_nutrient_requirements.get(crop_type, {})
            optimal_level = crop_requirements.get(nutrient.lower(), 0)
            
            deficiency_severity = self._assess_deficiency_severity(
                current_level, optimal_level
            )
            
            symptoms = self._get_deficiency_symptoms(nutrient, deficiency_severity)
            correction_methods = self._get_correction_methods(nutrient, deficiency_severity)
            
            return {
                'nutrient': nutrient,
                'current_level': current_level,
                'optimal_level': optimal_level,
                'deficiency_severity': deficiency_severity,
                'deficiency_percentage': self._calculate_deficiency_percentage(current_level, optimal_level),
                'symptoms': symptoms,
                'correction_methods': correction_methods,
                'recommended_fertilizers': self._get_nutrient_specific_fertilizers(nutrient),
                'application_timing': self._get_nutrient_application_timing(nutrient, crop_type),
                'interaction_warnings': self._get_nutrient_interactions(nutrient)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing nutrient {nutrient}: {e}")
            return {'error': f'Analysis failed for {nutrient}'}
    
    def get_organic_fertilizer_alternatives(
        self, 
        soil_data: Dict, 
        crop_type: str
    ) -> List[Dict]:
        """
        Get organic fertilizer alternatives for chemical fertilizers
        """
        try:
            organic_options = []
            
            deficiencies = self._analyze_nutrient_deficiencies(soil_data, crop_type)
            
            for deficiency in deficiencies:
                nutrient = deficiency.nutrient
                organic_fertilizers = self._get_organic_fertilizer_options(nutrient)
                
                for fertilizer in organic_fertilizers:
                    organic_options.append({
                        'name': fertilizer['name'],
                        'type': 'organic',
                        'nutrient_content': fertilizer['nutrients'],
                        'application_rate': self._calculate_organic_application_rate(
                            fertilizer, deficiency.correction_needed
                        ),
                        'benefits': fertilizer['benefits'],
                        'drawbacks': fertilizer['drawbacks'],
                        'cost_comparison': fertilizer['cost_factor'],
                        'availability': fertilizer['availability']
                    })
            
            # Remove duplicates and sort by effectiveness
            organic_options = self._deduplicate_and_rank_organics(organic_options)
            
            return organic_options[:10]  # Top 10 recommendations
            
        except Exception as e:
            logger.error(f"Error getting organic alternatives: {e}")
            return []
    
    def calculate_fertilizer_efficiency(
        self, 
        fertilizer_plan: Dict, 
        soil_data: Dict, 
        weather_data: Dict = None
    ) -> Dict:
        """
        Calculate expected efficiency of fertilizer plan
        """
        try:
            efficiency_factors = {
                'soil_ph_factor': self._calculate_ph_efficiency_factor(soil_data.get('soil_ph', 7.0)),
                'soil_moisture_factor': self._calculate_moisture_efficiency_factor(
                    soil_data.get('soil_moisture', 60)
                ),
                'organic_matter_factor': self._calculate_organic_matter_factor(
                    soil_data.get('organic_matter', 3.0)
                ),
                'weather_factor': self._calculate_weather_efficiency_factor(weather_data) if weather_data else 1.0,
                'application_timing_factor': 0.9,  # Assuming good timing
                'soil_temperature_factor': self._calculate_temperature_factor(
                    soil_data.get('soil_temperature', 20)
                )
            }
            
            overall_efficiency = 1.0
            for factor_name, factor_value in efficiency_factors.items():
                overall_efficiency *= factor_value
            
            # Cap efficiency between 0.3 and 1.0
            overall_efficiency = max(0.3, min(1.0, overall_efficiency))
            
            return {
                'overall_efficiency': round(overall_efficiency * 100, 1),  # as percentage
                'efficiency_factors': {k: round(v, 3) for k, v in efficiency_factors.items()},
                'limiting_factors': self._identify_limiting_factors(efficiency_factors),
                'improvement_suggestions': self._get_efficiency_improvement_suggestions(efficiency_factors),
                'expected_nutrient_uptake': {
                    'nitrogen': round(overall_efficiency * 0.7, 2),  # Typical N uptake efficiency
                    'phosphorus': round(overall_efficiency * 0.2, 2),  # Typical P uptake efficiency  
                    'potassium': round(overall_efficiency * 0.8, 2)   # Typical K uptake efficiency
                }
            }
            
        except Exception as e:
            logger.error(f"Error calculating fertilizer efficiency: {e}")
            return {'overall_efficiency': 60.0, 'error': 'Calculation failed'}
    
    def _analyze_nutrient_deficiencies(
        self, 
        soil_data: Dict, 
        crop_type: str
    ) -> List[NutrientDeficiency]:
        """
        Analyze soil data to identify nutrient deficiencies
        """
        deficiencies = []
        crop_requirements = self.crop_nutrient_requirements.get(crop_type, {})
        
        # Primary macronutrients
        nutrients_to_check = {
            'nitrogen': soil_data.get('nitrogen', 0),
            'phosphorus': soil_data.get('phosphorus', 0), 
            'potassium': soil_data.get('potassium', 0),
            'calcium': soil_data.get('calcium', 0),
            'magnesium': soil_data.get('magnesium', 0),
            'sulfur': soil_data.get('sulfur', 0)
        }
        
        for nutrient, current_level in nutrients_to_check.items():
            optimal_level = crop_requirements.get(nutrient, 0)
            
            if optimal_level > 0 and current_level < optimal_level:
                severity = self._assess_deficiency_severity(current_level, optimal_level)
                
                deficiency = NutrientDeficiency(
                    nutrient=nutrient,
                    current_level=current_level,
                    optimal_level=optimal_level,
                    severity=severity,
                    symptoms=self._get_deficiency_symptoms(nutrient, severity),
                    correction_needed=optimal_level - current_level
                )
                deficiencies.append(deficiency)
        
        return deficiencies
    
    def _generate_fertilizer_recommendations(
        self, 
        soil_data: Dict, 
        crop_type: str, 
        deficiencies: List[NutrientDeficiency], 
        field_size: float
    ) -> List[FertilizerRecommendation]:
        """
        Generate specific fertilizer recommendations
        """
        recommendations = []
        
        if not deficiencies:
            # Maintenance fertilization
            maintenance_rec = self._create_maintenance_fertilizer_rec(crop_type, field_size)
            recommendations.append(maintenance_rec)
            return recommendations
        
        # Group deficiencies by severity and type
        severe_deficiencies = [d for d in deficiencies if d.severity == 'severe']
        moderate_deficiencies = [d for d in deficiencies if d.severity == 'moderate']
        minor_deficiencies = [d for d in deficiencies if d.severity == 'low']
        
        # Handle severe deficiencies first
        if severe_deficiencies:
            for deficiency in severe_deficiencies:
                rec = self._create_specific_fertilizer_recommendation(
                    deficiency, crop_type, field_size, priority='high'
                )
                recommendations.append(rec)
        
        # Combine moderate deficiencies into balanced fertilizers
        if moderate_deficiencies:
            balanced_rec = self._create_balanced_fertilizer_recommendation(
                moderate_deficiencies, crop_type, field_size
            )
            recommendations.append(balanced_rec)
        
        # Handle minor deficiencies with slow-release or organic options
        if minor_deficiencies:
            organic_rec = self._create_organic_fertilizer_recommendation(
                minor_deficiencies, crop_type, field_size
            )
            recommendations.append(organic_rec)
        
        return recommendations
    
    def _create_specific_fertilizer_recommendation(
        self, 
        deficiency: NutrientDeficiency, 
        crop_type: str, 
        field_size: float, 
        priority: str = 'medium'
    ) -> FertilizerRecommendation:
        """
        Create recommendation for specific nutrient deficiency
        """
        nutrient = deficiency.nutrient
        correction_needed = deficiency.correction_needed
        
        # Select appropriate fertilizer
        suitable_fertilizers = self._get_nutrient_specific_fertilizers(nutrient)
        best_fertilizer = suitable_fertilizers[0]  # Simplified selection
        
        # Calculate application rate
        nutrient_content = best_fertilizer['nutrients'].get(nutrient, 10) / 100
        application_rate = (correction_needed * field_size) / nutrient_content
        
        # Adjust for efficiency factors
        application_rate *= 1.2  # Account for uptake efficiency
        
        return FertilizerRecommendation(
            fertilizer_type=best_fertilizer['name'],
            nutrient_composition=best_fertilizer['nutrients'],
            application_rate=round(application_rate, 1),
            application_method=best_fertilizer['application_method'],
            timing=self._get_nutrient_application_timing(nutrient, crop_type),
            cost_estimate=self._estimate_fertilizer_cost(
                best_fertilizer, application_rate, field_size
            ),
            expected_improvement={
                nutrient: f"Increase from {deficiency.current_level} to {deficiency.optimal_level}"
            },
            application_instructions=best_fertilizer['application_instructions'],
            safety_precautions=best_fertilizer['safety_precautions']
        )
    
    def _create_balanced_fertilizer_recommendation(
        self, 
        deficiencies: List[NutrientDeficiency], 
        crop_type: str, 
        field_size: float
    ) -> FertilizerRecommendation:
        """
        Create balanced fertilizer recommendation for multiple deficiencies
        """
        # Find balanced fertilizer that addresses multiple needs
        npk_needs = self._calculate_npk_needs(deficiencies)
        suitable_fertilizer = self._find_balanced_fertilizer(npk_needs)
        
        # Calculate application rate based on most limiting nutrient
        limiting_nutrient = max(deficiencies, key=lambda d: d.correction_needed / d.optimal_level)
        
        nutrient_content = suitable_fertilizer['nutrients'].get(limiting_nutrient.nutrient, 10) / 100
        application_rate = (limiting_nutrient.correction_needed * field_size) / nutrient_content
        
        expected_improvements = {}
        for deficiency in deficiencies:
            expected_improvements[deficiency.nutrient] = f"Partial correction expected"
        
        return FertilizerRecommendation(
            fertilizer_type=suitable_fertilizer['name'],
            nutrient_composition=suitable_fertilizer['nutrients'],
            application_rate=round(application_rate, 1),
            application_method=suitable_fertilizer['application_method'],
            timing=['pre-planting', 'mid-season'],
            cost_estimate=self._estimate_fertilizer_cost(
                suitable_fertilizer, application_rate, field_size
            ),
            expected_improvement=expected_improvements,
            application_instructions=suitable_fertilizer['application_instructions'],
            safety_precautions=suitable_fertilizer['safety_precautions']
        )
    
    def _create_soil_amendment_plan(
        self, 
        soil_data: Dict, 
        crop_type: str, 
        field_size: float
    ) -> SoilAmendmentPlan:
        """
        Create comprehensive soil amendment plan
        """
        current_ph = soil_data.get('soil_ph', 7.0)
        target_ph = self._get_target_ph(crop_type)
        organic_matter = soil_data.get('organic_matter', 3.0)
        
        ph_adjustment = {}
        if abs(current_ph - target_ph) > 0.3:
            ph_adjustment = self._calculate_ph_adjustment(current_ph, target_ph, field_size)
        
        organic_matter_plan = {}
        if organic_matter < 3.0:
            organic_matter_plan = self._calculate_organic_matter_plan(
                organic_matter, field_size
            )
        
        drainage_recs = []
        if soil_data.get('soil_moisture', 60) > 80:
            drainage_recs = self._get_drainage_recommendations(soil_data)
        
        total_cost = 0
        if ph_adjustment:
            total_cost += ph_adjustment.get('cost', 0)
        if organic_matter_plan:
            total_cost += organic_matter_plan.get('cost', 0)
        
        timeline = self._create_amendment_timeline(ph_adjustment, organic_matter_plan)
        
        return SoilAmendmentPlan(
            ph_adjustment=ph_adjustment,
            organic_matter_plan=organic_matter_plan,
            drainage_recommendations=drainage_recs,
            total_cost_estimate=total_cost,
            implementation_timeline=timeline
        )
    
    def _create_application_schedule(
        self, 
        fertilizer_recs: List[FertilizerRecommendation], 
        crop_type: str, 
        location_data: Dict = None
    ) -> Dict:
        """
        Create detailed fertilizer application schedule
        """
        schedule = {
            'pre_planting': [],
            'at_planting': [],
            'vegetative_stage': [],
            'flowering_stage': [],
            'post_harvest': []
        }
        
        crop_stages = self._get_crop_growth_stages(crop_type)
        
        for rec in fertilizer_recs:
            for timing in rec.timing:
                stage = self._map_timing_to_stage(timing)
                if stage in schedule:
                    schedule[stage].append({
                        'fertilizer': rec.fertilizer_type,
                        'rate': rec.application_rate,
                        'method': rec.application_method,
                        'instructions': rec.application_instructions[0] if rec.application_instructions else ''
                    })
        
        # Add timing details
        for stage in schedule:
            schedule[stage + '_timing'] = crop_stages.get(stage, 'As needed')
        
        return schedule
    
    def _calculate_cost_analysis(
        self, 
        fertilizer_recs: List[FertilizerRecommendation], 
        amendment_plan: SoilAmendmentPlan, 
        field_size: float, 
        location_data: Dict = None
    ) -> Dict:
        """
        Comprehensive cost analysis
        """
        fertilizer_costs = sum(rec.cost_estimate for rec in fertilizer_recs)
        amendment_costs = amendment_plan.total_cost_estimate
        
        # Add application costs (labor/equipment)
        application_costs = self._calculate_application_costs(field_size, len(fertilizer_recs))
        
        # Calculate per hectare costs
        cost_per_hectare = (fertilizer_costs + amendment_costs + application_costs) / field_size
        
        return {
            'fertilizer_costs': round(fertilizer_costs, 2),
            'soil_amendment_costs': round(amendment_costs, 2),
            'application_costs': round(application_costs, 2),
            'total_cost': round(fertilizer_costs + amendment_costs + application_costs, 2),
            'cost_per_hectare': round(cost_per_hectare, 2),
            'cost_breakdown': {
                'fertilizers': round((fertilizer_costs / (fertilizer_costs + amendment_costs + application_costs)) * 100, 1),
                'amendments': round((amendment_costs / (fertilizer_costs + amendment_costs + application_costs)) * 100, 1),
                'application': round((application_costs / (fertilizer_costs + amendment_costs + application_costs)) * 100, 1)
            },
            'roi_estimate': self._estimate_roi(cost_per_hectare, crop_type),
            'budget_alternatives': self._get_budget_alternatives(fertilizer_recs, amendment_plan)
        }
    
    def _load_fertilizer_database(self) -> Dict:
        """
        Load fertilizer database with compositions and properties
        """
        return {
            'urea': {
                'name': 'Urea (46-0-0)',
                'type': 'synthetic',
                'nutrients': {'nitrogen': 46, 'phosphorus': 0, 'potassium': 0},
                'application_method': 'broadcast_and_incorporate',
                'application_instructions': [
                    'Apply before planting and incorporate immediately',
                    'Can be side-dressed during growing season',
                    'Water after application to prevent nitrogen loss'
                ],
                'safety_precautions': [
                    'Avoid contact with skin and eyes',
                    'Store in dry place away from moisture',
                    'Do not apply on wet foliage'
                ],
                'cost_per_kg': 1.20
            },
            'dap': {
                'name': 'DAP (18-46-0)',
                'type': 'synthetic',
                'nutrients': {'nitrogen': 18, 'phosphorus': 46, 'potassium': 0},
                'application_method': 'band_placement',
                'application_instructions': [
                    'Apply in bands 2-3 inches from seed',
                    'Best applied at planting time',
                    'Incorporate into soil if broadcast'
                ],
                'safety_precautions': [
                    'Wear protective equipment during handling',
                    'Avoid inhaling dust',
                    'Keep away from heat and flames'
                ],
                'cost_per_kg': 1.50
            },
            'potash': {
                'name': 'Muriate of Potash (0-0-60)',
                'type': 'synthetic',
                'nutrients': {'nitrogen': 0, 'phosphorus': 0, 'potassium': 60},
                'application_method': 'broadcast_and_incorporate',
                'application_instructions': [
                    'Apply before planting and incorporate',
                    'Can be applied in fall for spring crops',
                    'Split application for sandy soils'
                ],
                'safety_precautions': [
                    'Handle with clean, dry hands',
                    'Store in dry, well-ventilated area',
                    'Avoid contact with moisture'
                ],
                'cost_per_kg': 1.30
            },
            'npk_balanced': {
                'name': 'NPK 15-15-15',
                'type': 'synthetic',
                'nutrients': {'nitrogen': 15, 'phosphorus': 15, 'potassium': 15},
                'application_method': 'broadcast_or_band',
                'application_instructions': [
                    'Versatile fertilizer for most crops',
                    'Apply at planting or as side-dress',
                    'Suitable for maintenance fertilization'
                ],
                'safety_precautions': [
                    'Standard fertilizer handling precautions',
                    'Keep away from children and pets',
                    'Wash hands after handling'
                ],
                'cost_per_kg': 1.40
            },
            'compost': {
                'name': 'Compost',
                'type': 'organic',
                'nutrients': {'nitrogen': 2, 'phosphorus': 1, 'potassium': 1},
                'application_method': 'broadcast_and_incorporate',
                'application_instructions': [
                    'Apply generous amounts (2-4 inches thick)',
                    'Incorporate into top 6 inches of soil',
                    'Best applied before planting season'
                ],
                'safety_precautions': [
                    'Generally safe to handle',
                    'Wear gloves when handling',
                    'Ensure compost is well-aged'
                ],
                'cost_per_kg': 0.15,
                'benefits': ['Improves soil structure', 'Adds organic matter', 'Slow release nutrients'],
                'drawbacks': ['Low nutrient concentration', 'Bulky to transport', 'Variable composition'],
                'availability': 'widely_available',
                'cost_factor': 0.6
            },
            'bone_meal': {
                'name': 'Bone Meal',
                'type': 'organic',
                'nutrients': {'nitrogen': 3, 'phosphorus': 15, 'potassium': 0, 'calcium': 24},
                'application_method': 'incorporate_at_planting',
                'application_instructions': [
                    'Mix into planting holes or rows',
                    'Apply at beginning of growing season',
                    'Slow release over entire season'
                ],
                'safety_precautions': [
                    'Wear dust mask when applying',
                    'Keep away from pets (attractive to dogs)',
                    'Wash hands thoroughly after use'
                ],
                'cost_per_kg': 2.50,
                'benefits': ['Slow release phosphorus', 'Adds calcium', 'Improves root development'],
                'drawbacks': ['Expensive', 'Slow acting', 'May attract animals'],
                'availability': 'garden_centers',
                'cost_factor': 1.8
            }
        }
    
    def _load_crop_nutrient_requirements(self) -> Dict:
        """
        Load crop-specific nutrient requirements
        """
        return {
            'corn': {
                'nitrogen': 3.0,
                'phosphorus': 0.6,
                'potassium': 2.5,
                'calcium': 0.4,
                'magnesium': 0.3,
                'sulfur': 0.2
            },
            'wheat': {
                'nitrogen': 2.5,
                'phosphorus': 0.4,
                'potassium': 1.8,
                'calcium': 0.3,
                'magnesium': 0.2,
                'sulfur': 0.15
            },
            'rice': {
                'nitrogen': 2.8,
                'phosphorus': 0.5,
                'potassium': 2.0,
                'calcium': 0.35,
                'magnesium': 0.25,
                'sulfur': 0.18
            },
            'tomatoes': {
                'nitrogen': 3.5,
                'phosphorus': 0.8,
                'potassium': 4.0,
                'calcium': 0.6,
                'magnesium': 0.4,
                'sulfur': 0.3
            },
            'potatoes': {
                'nitrogen': 2.2,
                'phosphorus': 0.5,
                'potassium': 3.5,
                'calcium': 0.3,
                'magnesium': 0.2,
                'sulfur': 0.2
            }
        }
    
    def _load_regional_pricing(self) -> Dict:
        """
        Load regional fertilizer pricing (simplified)
        """
        return {
            'default': {
                'urea': 1.20,
                'dap': 1.50, 
                'potash': 1.30,
                'npk_balanced': 1.40,
                'compost': 0.15,
                'bone_meal': 2.50
            }
        }
    
    # Helper methods for various calculations and analyses
    
    def _assess_deficiency_severity(self, current: float, optimal: float) -> str:
        """Assess severity of nutrient deficiency"""
        if current >= optimal * 0.8:
            return 'low'
        elif current >= optimal * 0.5:
            return 'moderate'
        else:
            return 'severe'
    
    def _get_deficiency_symptoms(self, nutrient: str, severity: str) -> List[str]:
        """Get visual symptoms of nutrient deficiency"""
        symptom_database = {
            'nitrogen': {
                'low': ['Slight yellowing of older leaves'],
                'moderate': ['Yellow older leaves', 'Reduced growth rate'],
                'severe': ['Severe chlorosis', 'Stunted growth', 'Poor yield']
            },
            'phosphorus': {
                'low': ['Delayed maturity', 'Reduced root development'],
                'moderate': ['Purple leaf coloration', 'Poor fruit/seed development'],
                'severe': ['Severe stunting', 'Dark green leaves with purple tinge']
            },
            'potassium': {
                'low': ['Marginal leaf burn on older leaves'],
                'moderate': ['Brown leaf edges', 'Weak stems'],
                'severe': ['Severe leaf burn', 'Lodging', 'Poor disease resistance']
            }
        }
        
        return symptom_database.get(nutrient, {}).get(severity, ['Symptoms not documented'])
    
    def _get_nutrient_specific_fertilizers(self, nutrient: str) -> List[Dict]:
        """Get fertilizers high in specific nutrient"""
        high_nutrient_fertilizers = {
            'nitrogen': ['urea', 'npk_balanced'],
            'phosphorus': ['dap', 'bone_meal', 'npk_balanced'],
            'potassium': ['potash', 'npk_balanced']
        }
        
        fertilizer_names = high_nutrient_fertilizers.get(nutrient, ['npk_balanced'])
        return [self.fertilizer_database[name] for name in fertilizer_names if name in self.fertilizer_database]
    
    def _get_organic_fertilizer_options(self, nutrient: str) -> List[Dict]:
        """Get organic options for specific nutrient"""
        organic_options = []
        for fert_name, fert_data in self.fertilizer_database.items():
            if fert_data['type'] == 'organic' and fert_data['nutrients'].get(nutrient, 0) > 0:
                organic_options.append(fert_data)
        
        return organic_options if organic_options else [self.fertilizer_database.get('compost', {})]
    
    def _estimate_fertilizer_cost(self, fertilizer: Dict, application_rate: float, field_size: float) -> float:
        """Estimate cost of fertilizer application"""
        cost_per_kg = fertilizer.get('cost_per_kg', 1.0)
        total_kg_needed = application_rate * field_size
        return total_kg_needed * cost_per_kg
    
    def _calculate_ph_adjustment(self, current_ph: float, target_ph: float, field_size: float) -> Dict:
        """Calculate lime/sulfur needed for pH adjustment"""
        ph_difference = target_ph - current_ph
        
        if ph_difference > 0:  # Need to raise pH (add lime)
            lime_needed = abs(ph_difference) * 2000 * field_size  # Simplified calculation
            return {
                'amendment': 'Agricultural Lime',
                'amount_needed': round(lime_needed, 1),
                'application_method': 'Broadcast and incorporate',
                'cost': lime_needed * 0.10,  # $0.10 per kg of lime
                'expected_change': f'Raise pH from {current_ph} to {target_ph}'
            }
        elif ph_difference < 0:  # Need to lower pH (add sulfur)
            sulfur_needed = abs(ph_difference) * 500 * field_size  # Simplified calculation  
            return {
                'amendment': 'Elemental Sulfur',
                'amount_needed': round(sulfur_needed, 1),
                'application_method': 'Broadcast and incorporate',
                'cost': sulfur_needed * 0.80,  # $0.80 per kg of sulfur
                'expected_change': f'Lower pH from {current_ph} to {target_ph}'
            }
        else:
            return {}
    
    def _calculate_organic_matter_plan(self, current_om: float, field_size: float) -> Dict:
        """Calculate organic matter improvement plan"""
        target_om = 4.0  # Target 4% organic matter
        om_deficit = target_om - current_om
        
        compost_needed = om_deficit * 10000 * field_size  # kg per hectare estimation
        
        return {
            'amendment': 'Compost or Well-aged Manure',
            'amount_needed': round(compost_needed, 1),
            'application_method': 'Broadcast and incorporate deeply',
            'cost': compost_needed * 0.15,  # $0.15 per kg
            'expected_change': f'Increase OM from {current_om}% to {target_om}%',
            'timeline': '2-3 applications over 2 years for best results'
        }
    
    def _create_monitoring_plan(self, crop_type: str) -> Dict:
        """Create monitoring plan for fertilizer effectiveness"""
        return {
            'soil_testing_schedule': [
                'Pre-season soil test',
                'Mid-season tissue test',  
                'Post-harvest soil test'
            ],
            'visual_monitoring': [
                'Weekly plant health checks',
                'Monitor for deficiency symptoms',
                'Track growth rate and color'
            ],
            'yield_tracking': [
                'Record yield at harvest',
                'Compare to previous years',
                'Calculate ROI on fertilizer investment'
            ],
            'adjustment_triggers': [
                'Soil test shows continued deficiency',
                'Visual symptoms appear',
                'Yield targets not met'
            ]
        }
    
    def _get_environmental_guidelines(self, location_data: Dict = None) -> List[str]:
        """Get environmental guidelines for fertilizer use"""
        return [
            'Follow 4R nutrient stewardship: Right source, Right rate, Right time, Right place',
            'Avoid application before heavy rain to prevent runoff',
            'Use buffer zones near water bodies',
            'Consider cover crops to reduce nutrient leaching',
            'Test soil before applying to avoid over-fertilization',
            'Use precision application techniques when possible',
            'Store fertilizers properly to prevent contamination'
        ]
    
    # Additional helper methods for complex calculations...
    
    def _predict_outcomes(self, soil_data: Dict, fertilizer_recs: List[FertilizerRecommendation], crop_type: str) -> Dict:
        """Predict expected outcomes from fertilizer plan"""
        return {
            'expected_yield_increase': '15-25% above unfertilized baseline',
            'soil_health_improvement': 'Moderate improvement expected over 1-2 seasons',
            'nutrient_balance_timeline': '6-8 weeks for mobile nutrients, 1-2 seasons for phosphorus',
            'environmental_impact': 'Low impact with proper application timing and rates'
        }
    
    def _get_fallback_fertilizer_plan(self, crop_type: str, field_size: float) -> Dict:
        """Provide basic fertilizer plan when detailed analysis fails"""
        return {
            'fertilizer_recommendations': [{
                'fertilizer_type': 'NPK 15-15-15',
                'application_rate': 200.0,
                'timing': ['pre-planting'],
                'cost_estimate': 200.0 * field_size
            }],
            'note': 'Basic recommendation - conduct soil test for detailed plan'
        }
    
    # Additional helper methods for complete functionality
    
    def _calculate_deficiency_percentage(self, current: float, optimal: float) -> float:
        """Calculate deficiency percentage"""
        if optimal <= 0:
            return 0
        return max(0, (optimal - current) / optimal * 100)
    
    def _get_correction_methods(self, nutrient: str, severity: str) -> List[str]:
        """Get correction methods for nutrient deficiency"""
        methods = {
            'nitrogen': [
                'Apply nitrogen fertilizer (urea, ammonium sulfate)',
                'Add compost or well-decomposed manure',
                'Plant nitrogen-fixing cover crops'
            ],
            'phosphorus': [
                'Apply phosphorus fertilizer (DAP, TSP)',
                'Add bone meal or rock phosphate',
                'Incorporate organic matter to improve availability'
            ],
            'potassium': [
                'Apply potassium fertilizer (muriate of potash)',
                'Add wood ash or kelp meal',
                'Use compost rich in potassium'
            ]
        }
        return methods.get(nutrient, ['Consult agricultural expert for specific recommendations'])
    
    def _get_nutrient_application_timing(self, nutrient: str, crop_type: str) -> List[str]:
        """Get optimal timing for nutrient application"""
        timing_map = {
            'nitrogen': ['pre-planting', 'side-dress at vegetative stage'],
            'phosphorus': ['pre-planting', 'at planting'],
            'potassium': ['pre-planting', 'mid-season']
        }
        return timing_map.get(nutrient, ['pre-planting'])
    
    def _get_nutrient_interactions(self, nutrient: str) -> List[str]:
        """Get nutrient interaction warnings"""
        interactions = {
            'nitrogen': [
                'Excess nitrogen can reduce potassium uptake',
                'High nitrogen delays maturity'
            ],
            'phosphorus': [
                'High phosphorus can tie up zinc and iron',
                'Phosphorus availability decreases in alkaline soils'
            ],
            'potassium': [
                'Potassium competes with magnesium and calcium',
                'Deficiency increases disease susceptibility'
            ]
        }
        return interactions.get(nutrient, [])
    
    def _calculate_organic_application_rate(self, fertilizer: Dict, correction_needed: float) -> float:
        """Calculate application rate for organic fertilizers"""
        nutrient_content = max(fertilizer.get('nutrients', {}).values())
        if nutrient_content > 0:
            return (correction_needed * 100) / (nutrient_content / 100)
        return 500  # Default organic application rate
    
    def _deduplicate_and_rank_organics(self, organic_options: List[Dict]) -> List[Dict]:
        """Remove duplicates and rank organic options"""
        seen_names = set()
        unique_options = []
        
        for option in organic_options:
            if option['name'] not in seen_names:
                seen_names.add(option['name'])
                unique_options.append(option)
        
        # Sort by effectiveness (nutrient content and cost factor)
        unique_options.sort(key=lambda x: x.get('cost_comparison', 1.0))
        return unique_options
    
    def _calculate_ph_efficiency_factor(self, ph: float) -> float:
        """Calculate efficiency factor based on soil pH"""
        if 6.0 <= ph <= 7.5:
            return 1.0
        elif 5.5 <= ph <= 8.0:
            return 0.85
        else:
            return 0.6
    
    def _calculate_moisture_efficiency_factor(self, moisture: float) -> float:
        """Calculate efficiency factor based on soil moisture"""
        if 40 <= moisture <= 70:
            return 1.0
        elif 30 <= moisture <= 80:
            return 0.85
        else:
            return 0.6
    
    def _calculate_organic_matter_factor(self, om: float) -> float:
        """Calculate efficiency factor based on organic matter"""
        if om >= 3.0:
            return 1.0
        elif om >= 2.0:
            return 0.85
        else:
            return 0.7
    
    def _calculate_weather_efficiency_factor(self, weather_data: Dict) -> float:
        """Calculate efficiency factor based on weather conditions"""
        if not weather_data:
            return 0.9
        
        temp = weather_data.get('temperature', 25)
        rainfall = weather_data.get('rainfall_24h', 5)
        
        factor = 1.0
        
        if temp < 10 or temp > 35:
            factor *= 0.7
        elif temp < 15 or temp > 30:
            factor *= 0.85
        
        if rainfall > 25:
            factor *= 0.6  # Heavy rain reduces efficiency
        elif rainfall < 1:
            factor *= 0.8   # Dry conditions reduce uptake
        
        return factor
    
    def _calculate_temperature_factor(self, soil_temp: float) -> float:
        """Calculate efficiency factor based on soil temperature"""
        if 15 <= soil_temp <= 25:
            return 1.0
        elif 10 <= soil_temp <= 30:
            return 0.85
        else:
            return 0.6
    
    def _identify_limiting_factors(self, efficiency_factors: Dict) -> List[str]:
        """Identify the most limiting factors"""
        limiting = []
        for factor, value in efficiency_factors.items():
            if value < 0.7:
                limiting.append(factor.replace('_factor', '').replace('_', ' ').title())
        return limiting
    
    def _get_efficiency_improvement_suggestions(self, efficiency_factors: Dict) -> List[str]:
        """Get suggestions to improve fertilizer efficiency"""
        suggestions = []
        
        if efficiency_factors.get('soil_ph_factor', 1.0) < 0.8:
            suggestions.append('Adjust soil pH to 6.0-7.5 range for optimal nutrient uptake')
        
        if efficiency_factors.get('soil_moisture_factor', 1.0) < 0.8:
            suggestions.append('Maintain soil moisture between 40-70% for best results')
        
        if efficiency_factors.get('organic_matter_factor', 1.0) < 0.8:
            suggestions.append('Increase soil organic matter through compost addition')
        
        if efficiency_factors.get('weather_factor', 1.0) < 0.8:
            suggestions.append('Time applications to avoid extreme weather conditions')
        
        return suggestions
    
    def _get_target_ph(self, crop_type: str) -> float:
        """Get target pH for specific crop"""
        ph_targets = {
            'corn': 6.5,
            'wheat': 6.8,
            'rice': 6.0,
            'tomatoes': 6.2,
            'potatoes': 5.8
        }
        return ph_targets.get(crop_type, 6.5)
    
    def _get_drainage_recommendations(self, soil_data: Dict) -> List[str]:
        """Get drainage improvement recommendations"""
        return [
            'Install subsurface drainage tiles',
            'Create raised beds for better drainage',
            'Add organic matter to improve soil structure',
            'Avoid compaction by limiting traffic on wet soils'
        ]
    
    def _create_amendment_timeline(self, ph_adjustment: Dict, organic_matter_plan: Dict) -> Dict:
        """Create timeline for soil amendments"""
        timeline = {
            'immediate': [],
            'within_1_month': [],
            'within_3_months': [],
            'next_season': []
        }
        
        if ph_adjustment:
            timeline['within_1_month'].append(f"Apply {ph_adjustment['amendment']}")
        
        if organic_matter_plan:
            timeline['within_3_months'].append('Begin organic matter incorporation')
            timeline['next_season'].append('Complete organic matter program')
        
        return timeline
    
    def _get_crop_growth_stages(self, crop_type: str) -> Dict:
        """Get growth stages timing for crop"""
        stages = {
            'pre_planting': '2-4 weeks before planting',
            'at_planting': 'During planting operation',
            'vegetative_stage': '4-6 weeks after planting',
            'flowering_stage': '8-10 weeks after planting',
            'post_harvest': 'After harvest completion'
        }
        return stages
    
    def _map_timing_to_stage(self, timing: str) -> str:
        """Map timing description to growth stage"""
        timing_map = {
            'pre-planting': 'pre_planting',
            'at_planting': 'at_planting',
            'side-dress': 'vegetative_stage',
            'mid-season': 'vegetative_stage',
            'flowering': 'flowering_stage'
        }
        return timing_map.get(timing, 'pre_planting')
    
    def _calculate_application_costs(self, field_size: float, num_applications: int) -> float:
        """Calculate application costs (labor and equipment)"""
        cost_per_hectare_per_app = 25.0  # Estimated cost
        return field_size * num_applications * cost_per_hectare_per_app
    
    def _estimate_roi(self, cost_per_hectare: float, crop_type: str) -> Dict:
        """Estimate return on investment"""
        # Simplified ROI estimation
        expected_yield_increase = 0.20  # 20% increase
        
        crop_values = {
            'corn': 400,     # $ per hectare
            'wheat': 350,
            'rice': 500,
            'tomatoes': 2000,
            'potatoes': 800
        }
        
        base_value = crop_values.get(crop_type, 500)
        additional_value = base_value * expected_yield_increase
        net_benefit = additional_value - cost_per_hectare
        roi_percentage = (net_benefit / cost_per_hectare) * 100 if cost_per_hectare > 0 else 0
        
        return {
            'expected_additional_revenue': round(additional_value, 2),
            'net_benefit': round(net_benefit, 2),
            'roi_percentage': round(roi_percentage, 1),
            'payback_period': '1 season' if roi_percentage > 50 else '2-3 seasons'
        }
    
    def _get_budget_alternatives(self, fertilizer_recs: List, amendment_plan) -> List[Dict]:
        """Get budget-friendly alternatives"""
        alternatives = [
            {
                'option': 'Organic-focused approach',
                'description': 'Use compost and organic fertilizers primarily',
                'cost_reduction': '30-40%',
                'tradeoffs': 'Slower response, multiple applications needed'
            },
            {
                'option': 'Split application',
                'description': 'Spread applications over multiple seasons',
                'cost_reduction': 'Spread over time',
                'tradeoffs': 'Delayed full benefits'
            }
        ]
        return alternatives
    
    def _apply_budget_constraints(self, fertilizer_recs: List, amendment_plan, budget: Dict):
        """Apply budget constraints to recommendations"""
        # Simplified budget constraint application
        # In production, this would be more sophisticated
        return fertilizer_recs, amendment_plan
    
    def _calculate_npk_needs(self, deficiencies: List) -> Dict:
        """Calculate NPK needs from deficiencies"""
        needs = {'N': 0, 'P': 0, 'K': 0}
        
        nutrient_map = {
            'nitrogen': 'N',
            'phosphorus': 'P', 
            'potassium': 'K'
        }
        
        for deficiency in deficiencies:
            nutrient_key = nutrient_map.get(deficiency.nutrient)
            if nutrient_key:
                needs[nutrient_key] = deficiency.correction_needed
        
        return needs
    
    def _find_balanced_fertilizer(self, npk_needs: Dict) -> Dict:
        """Find balanced fertilizer that matches needs"""
        # Return NPK balanced fertilizer as default
        return self.fertilizer_database.get('npk_balanced', {})
    
    def _create_maintenance_fertilizer_rec(self, crop_type: str, field_size: float):
        """Create maintenance fertilizer recommendation"""
        balanced_fertilizer = self.fertilizer_database['npk_balanced']
        
        return FertilizerRecommendation(
            fertilizer_type=balanced_fertilizer['name'],
            nutrient_composition=balanced_fertilizer['nutrients'],
            application_rate=150.0,  # kg per hectare
            application_method=balanced_fertilizer['application_method'],
            timing=['pre-planting'],
            cost_estimate=self._estimate_fertilizer_cost(balanced_fertilizer, 150.0, field_size),
            expected_improvement={'general': 'Maintain current soil fertility levels'},
            application_instructions=balanced_fertilizer['application_instructions'],
            safety_precautions=balanced_fertilizer['safety_precautions']
        )
    
    def _create_organic_fertilizer_recommendation(self, deficiencies: List, crop_type: str, field_size: float):
        """Create organic fertilizer recommendation for minor deficiencies"""
        compost = self.fertilizer_database['compost']
        
        return FertilizerRecommendation(
            fertilizer_type=compost['name'],
            nutrient_composition=compost['nutrients'],
            application_rate=2000.0,  # kg per hectare (2 tonnes)
            application_method=compost['application_method'],
            timing=['pre-planting'],
            cost_estimate=self._estimate_fertilizer_cost(compost, 2000.0, field_size),
            expected_improvement={'organic_matter': 'Gradual improvement in soil health and nutrient availability'},
            application_instructions=compost['application_instructions'],
            safety_precautions=compost['safety_precautions']
        )
    
    def _summarize_soil_condition(self, soil_data: Dict) -> Dict:
        """Summarize current soil condition"""
        ph = soil_data.get('soil_ph', 7.0)
        moisture = soil_data.get('soil_moisture', 60)
        nitrogen = soil_data.get('nitrogen', 2.0)
        phosphorus = soil_data.get('phosphorus', 0.5)
        potassium = soil_data.get('potassium', 1.5)
        
        condition = 'Good'
        if ph < 5.5 or ph > 8.5 or nitrogen < 1.0 or phosphorus < 0.3 or potassium < 1.0:
            condition = 'Needs Improvement'
        elif ph < 6.0 or ph > 8.0 or nitrogen < 1.5 or phosphorus < 0.4 or potassium < 1.2:
            condition = 'Fair'
        
        return {
            'overall_condition': condition,
            'ph_status': 'Optimal' if 6.0 <= ph <= 7.5 else 'Needs Adjustment',
            'nutrient_status': {
                'nitrogen': 'Adequate' if nitrogen >= 2.0 else 'Low',
                'phosphorus': 'Adequate' if phosphorus >= 0.5 else 'Low', 
                'potassium': 'Adequate' if potassium >= 1.5 else 'Low'
            },
            'moisture_status': 'Good' if 40 <= moisture <= 70 else 'Monitor',
            'key_concerns': self._identify_key_concerns(soil_data)
        }
    
    def _identify_key_concerns(self, soil_data: Dict) -> List[str]:
        """Identify key soil concerns"""
        concerns = []
        
        ph = soil_data.get('soil_ph', 7.0)
        if ph < 5.5:
            concerns.append('Soil is too acidic')
        elif ph > 8.5:
            concerns.append('Soil is too alkaline')
        
        if soil_data.get('nitrogen', 2.0) < 1.0:
            concerns.append('Severe nitrogen deficiency')
        
        if soil_data.get('soil_moisture', 60) > 85:
            concerns.append('Risk of waterlogging')
        elif soil_data.get('soil_moisture', 60) < 25:
            concerns.append('Very dry soil conditions')
        
        return concerns

# Singleton instance
fertilizer_recommendation_service = FertilizerRecommendationService()
