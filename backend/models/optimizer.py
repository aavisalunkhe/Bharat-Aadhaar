import pandas as pd
import numpy as np
import pulp
from typing import Dict, List
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config import CAPACITY_PER_STAFF, COST_PER_STAFF, SERVICE_LEVEL_TARGET

class ResourceAllocator:
    def __init__(self, 
                 capacity_per_staff: int = CAPACITY_PER_STAFF,
                 cost_per_staff: float = COST_PER_STAFF,
                 service_level_target: float = SERVICE_LEVEL_TARGET):
        self.capacity = capacity_per_staff
        self.cost = cost_per_staff
        self.sla = service_level_target
    
    def optimize(self, 
                 demand_forecast: pd.DataFrame,
                 budget: float = None) -> Dict:
        
        prob = pulp.LpProblem("StaffAllocation", pulp.LpMinimize)
        
        districts = demand_forecast['district'].unique().tolist()
        dates = demand_forecast['date'].unique().tolist()
        
        staff_vars = {}
        for d in districts:
            for t in dates:
                var_name = f"staff_{d}_{t}".replace(" ", "_").replace("-", "_")
                staff_vars[(d, t)] = pulp.LpVariable(var_name, lowBound=0, cat='Integer')
        
        prob += pulp.lpSum([
            staff_vars[(d, t)] * self.cost 
            for d in districts for t in dates
        ])
        
        for _, row in demand_forecast.iterrows():
            d, t = row['district'], row['date']
            demand = row['expected_demand']
            prob += staff_vars[(d, t)] * self.capacity >= demand * self.sla
        
        if budget:
            prob += pulp.lpSum([
                staff_vars[(d, t)] * self.cost 
                for d in districts for t in dates
            ]) <= budget
        
        prob.solve(pulp.PULP_CBC_CMD(msg=0))
        
        allocations = []
        total_cost = 0
        staff_by_district = {}
        
        for _, row in demand_forecast.iterrows():
            d, t = row['district'], row['date']
            staff = int(staff_vars[(d, t)].value() or 0)
            daily_cost = staff * self.cost
            coverage = min(1.0, (staff * self.capacity) / (row['expected_demand'] + 1))
            
            allocations.append({
                'district': d,
                'date': str(t),
                'expected_demand': int(row['expected_demand']),
                'staff_allocated': staff,
                'daily_cost': daily_cost,
                'expected_coverage': round(coverage, 2)
            })
            
            total_cost += daily_cost
            staff_by_district[d] = staff_by_district.get(d, 0) + staff
        
        avg_coverage = np.mean([a['expected_coverage'] for a in allocations])
        
        return {
            'status': pulp.LpStatus[prob.status],
            'allocations': allocations,
            'summary': {
                'total_cost': total_cost,
                'budget_utilization': total_cost / budget if budget else None,
                'avg_coverage': round(avg_coverage, 2),
                'staff_by_district': staff_by_district
            }
        }
    
    def simulate_scenarios(self, 
                          demand_forecast: pd.DataFrame,
                          n_scenarios: int = 100) -> Dict:
        
        base_result = self.optimize(demand_forecast)
        
        scenario_costs = []
        scenario_coverages = []
        
        for _ in range(n_scenarios):
            sim_forecast = demand_forecast.copy()
            noise = np.random.normal(1, 0.15, len(sim_forecast))
            sim_forecast['expected_demand'] = (sim_forecast['expected_demand'] * noise).astype(int)
            sim_forecast['expected_demand'] = sim_forecast['expected_demand'].clip(lower=0)
            
            result = self.optimize(sim_forecast)
            scenario_costs.append(result['summary']['total_cost'])
            scenario_coverages.append(result['summary']['avg_coverage'])
        
        return {
            'base_allocation': base_result,
            'scenario_analysis': {
                'cost_mean': np.mean(scenario_costs),
                'cost_std': np.std(scenario_costs),
                'cost_p95': np.percentile(scenario_costs, 95),
                'coverage_mean': np.mean(scenario_coverages),
                'coverage_min': np.min(scenario_coverages)
            }
        }
