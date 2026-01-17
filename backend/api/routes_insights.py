from flask import Blueprint, jsonify
from pathlib import Path
import pandas as pd
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import CLEANED_DATA_DIR, DOCS_DIR
# UIDAI_1705

insights_bp = Blueprint('insights', __name__)

_insights_cache = None

def _compute_insights():
    global _insights_cache
    if _insights_cache:
        return _insights_cache
    
    bio = pd.read_csv(CLEANED_DATA_DIR / "biometric_cleaned.csv")
    demo = pd.read_csv(CLEANED_DATA_DIR / "demographic_cleaned.csv")
    enrol = pd.read_csv(CLEANED_DATA_DIR / "enrolment_cleaned.csv")
    
    total_bio = bio['total'].sum()
    total_demo = demo['total'].sum()
    total_enrol = enrol['total'].sum()
    
    child_enrol = enrol['age_0_5'].sum()
    child_pct = child_enrol / total_enrol * 100
    
    update_to_enrol_ratio = (total_bio + total_demo) / total_enrol
    
    region_bio = bio.groupby('region')['total'].sum().to_dict()
    region_demo = demo.groupby('region')['total'].sum().to_dict()
    region_enrol = enrol.groupby('region')['total'].sum().to_dict()
    
    top_states_bio = bio.groupby('state')['total'].sum().nlargest(10).to_dict()
    top_states_enrol = enrol.groupby('state')['total'].sum().nlargest(10).to_dict()
    
    state_age = enrol.groupby('state').agg({
        'age_0_5': 'sum',
        'age_5_17': 'sum',
        'age_18_greater': 'sum',
        'total': 'sum'
    }).nlargest(10, 'total')
    state_age['child_pct'] = (state_age['age_0_5'] / state_age['total'] * 100).round(1)
    state_demographics = state_age[['total', 'child_pct']].to_dict('index')
    
    _insights_cache = {
        'summary': {
            'total_biometric_updates': int(total_bio),
            'total_demographic_updates': int(total_demo),
            'total_new_enrolments': int(total_enrol),
            'total_transactions': int(total_bio + total_demo + total_enrol),
            'child_enrolment_pct': round(child_pct, 1),
            'update_to_enrolment_ratio': round(update_to_enrol_ratio, 2),
            'ecosystem_maturity': 'Mature' if update_to_enrol_ratio > 3 else 'Growing'
        },
        'regional': {
            'biometric': region_bio,
            'demographic': region_demo,
            'enrolment': region_enrol
        },
        'top_states': {
            'by_biometric': top_states_bio,
            'by_enrolment': top_states_enrol
        },
        'state_demographics': state_demographics,
        'policy_insights': [
            {
                'title': 'Strong Birth Registration Coverage',
                'finding': f'{child_pct:.1f}% of new enrolments are children 0-5',
                'implication': 'Continue hospital-based enrolment programs'
            },
            {
                'title': 'Mature Aadhaar Ecosystem',
                'finding': f'Update-to-Enrolment ratio of {update_to_enrol_ratio:.1f}',
                'implication': 'Focus on service quality over coverage expansion'
            },
            {
                'title': 'Central India Dominance',
                'finding': f'Central region accounts for {region_bio.get("Central", 0) / sum(region_bio.values()) * 100:.1f}% of biometric updates',
                'implication': 'Study Central state models for high-volume processing'
            }
        ]
    }
    
    return _insights_cache


@insights_bp.route('/insights', methods=['GET'])
def get_insights():
    try:
        insights = _compute_insights()
        return jsonify({
            'status': 'success',
            **insights
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
# Bhargavi Salunkhe

@insights_bp.route('/insights/summary', methods=['GET'])
def get_summary():
    try:
        insights = _compute_insights()
        return jsonify({
            'status': 'success',
            **insights['summary']
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@insights_bp.route('/insights/regional', methods=['GET'])
def get_regional():
    try:
        insights = _compute_insights()
        return jsonify({
            'status': 'success',
            'regional': insights['regional']
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@insights_bp.route('/insights/policy', methods=['GET'])
def get_policy_insights():
    try:
        insights = _compute_insights()
        return jsonify({
            'status': 'success',
            'insights': insights['policy_insights']
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
