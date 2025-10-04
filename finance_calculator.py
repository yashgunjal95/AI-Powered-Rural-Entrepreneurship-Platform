#finance_calculator.py
"""
Interactive financial calculator with ROI, break-even analysis, and editable assumptions.
Provides dynamic financial modeling for rural entrepreneurs.
"""

import json
from typing import Dict, Any, List, Optional
from scipy import optimize
import numpy as np


def calculate_breakeven(
    fixed_costs: float,
    variable_cost_per_unit: float,
    selling_price_per_unit: float
) -> Dict[str, Any]:
    """
    Calculate break-even point in units and revenue.
    
    Args:
        fixed_costs: Monthly fixed costs (rent, salaries, etc.)
        variable_cost_per_unit: Cost per unit produced
        selling_price_per_unit: Selling price per unit
    
    Returns:
        Dictionary with break-even analysis
    """
    if selling_price_per_unit <= variable_cost_per_unit:
        return {
            "error": "Selling price must be greater than variable cost per unit",
            "breakeven_units": None,
            "breakeven_revenue": None
        }
    
    contribution_margin = selling_price_per_unit - variable_cost_per_unit
    breakeven_units = fixed_costs / contribution_margin
    breakeven_revenue = breakeven_units * selling_price_per_unit
    
    # Calculate margin of safety at different volumes
    target_units = [int(breakeven_units * multiplier) for multiplier in [1.2, 1.5, 2.0]]
    projections = []
    
    for units in target_units:
        revenue = units * selling_price_per_unit
        total_variable_cost = units * variable_cost_per_unit
        profit = revenue - fixed_costs - total_variable_cost
        margin_of_safety = ((units - breakeven_units) / units) * 100 if units > 0 else 0
        
        projections.append({
            "units": units,
            "revenue": round(revenue, 2),
            "profit": round(profit, 2),
            "margin_of_safety_percent": round(margin_of_safety, 2)
        })
    
    return {
        "breakeven_units": round(breakeven_units, 2),
        "breakeven_revenue": round(breakeven_revenue, 2),
        "contribution_margin": round(contribution_margin, 2),
        "contribution_margin_ratio": round((contribution_margin / selling_price_per_unit) * 100, 2),
        "projections": projections,
        "recommendation": f"You need to sell {int(breakeven_units)} units to break even. Target {int(breakeven_units * 1.5)} units for sustainable profit."
    }


def calculate_roi(
    initial_investment: float,
    monthly_profit: float,
    time_period_months: int = 12
) -> Dict[str, Any]:
    """
    Calculate ROI and payback period.
    
    Args:
        initial_investment: Initial capital invested
        monthly_profit: Average monthly profit
        time_period_months: Time period for ROI calculation
    
    Returns:
        Dictionary with ROI analysis
    """
    if initial_investment <= 0:
        return {"error": "Initial investment must be positive", "roi": None}
    
    if monthly_profit <= 0:
        return {
            "roi": -100,
            "payback_period_months": None,
            "payback_period_years": None,
            "message": "Business is not profitable. Monthly profit is negative or zero."
        }
    
    total_profit = monthly_profit * time_period_months
    roi = (total_profit / initial_investment) * 100
    payback_period_months = initial_investment / monthly_profit
    payback_period_years = payback_period_months / 12
    
    # Calculate year-by-year projection
    yearly_projection = []
    for year in range(1, 6):  # 5-year projection
        cumulative_profit = monthly_profit * 12 * year
        cumulative_roi = (cumulative_profit / initial_investment) * 100
        net_position = cumulative_profit - initial_investment
        
        yearly_projection.append({
            "year": year,
            "cumulative_profit": round(cumulative_profit, 2),
            "cumulative_roi": round(cumulative_roi, 2),
            "net_position": round(net_position, 2)
        })
    
    return {
        "roi": round(roi, 2),
        "payback_period_months": round(payback_period_months, 2),
        "payback_period_years": round(payback_period_years, 2),
        "total_profit": round(total_profit, 2),
        "yearly_projection": yearly_projection,
        "rating": "Excellent" if roi > 50 else "Good" if roi > 25 else "Moderate" if roi > 10 else "Low",
        "recommendation": f"ROI of {round(roi, 1)}% over {time_period_months} months. Payback in {round(payback_period_years, 1)} years."
    }


def calculate_loan_emi(
    principal: float,
    annual_interest_rate: float,
    tenure_months: int
) -> Dict[str, Any]:
    """
    Calculate loan EMI and total repayment.
    
    Args:
        principal: Loan amount
        annual_interest_rate: Annual interest rate (percentage)
        tenure_months: Loan tenure in months
    
    Returns:
        Dictionary with EMI details
    """
    if principal <= 0 or annual_interest_rate < 0 or tenure_months <= 0:
        return {"error": "Invalid loan parameters", "emi": None}
    
    monthly_rate = annual_interest_rate / (12 * 100)
    
    if monthly_rate == 0:
        emi = principal / tenure_months
    else:
        emi = principal * monthly_rate * ((1 + monthly_rate) ** tenure_months) / (((1 + monthly_rate) ** tenure_months) - 1)
    
    total_payment = emi * tenure_months
    total_interest = total_payment - principal
    
    # Amortization schedule (first 12 months)
    amortization = []
    balance = principal
    
    for month in range(1, min(13, tenure_months + 1)):
        interest_payment = balance * monthly_rate
        principal_payment = emi - interest_payment
        balance -= principal_payment
        
        amortization.append({
            "month": month,
            "emi": round(emi, 2),
            "principal": round(principal_payment, 2),
            "interest": round(interest_payment, 2),
            "balance": round(balance, 2)
        })
    
    return {
        "emi": round(emi, 2),
        "total_payment": round(total_payment, 2),
        "total_interest": round(total_interest, 2),
        "interest_percentage": round((total_interest / principal) * 100, 2),
        "tenure_months": tenure_months,
        "tenure_years": round(tenure_months / 12, 1),
        "amortization_schedule": amortization,
        "recommendation": f"Monthly EMI: ₹{round(emi, 0):,}. Total interest: ₹{round(total_interest, 0):,} ({round((total_interest / principal) * 100, 1)}% of loan)."
    }


def simulate_cash_flow(
    initial_cash: float,
    monthly_revenue: float,
    monthly_expenses: float,
    months: int = 12,
    seasonal_factor: Optional[List[float]] = None
) -> Dict[str, Any]:
    """
    Simulate monthly cash flow with seasonal variations.
    
    Args:
        initial_cash: Starting cash balance
        monthly_revenue: Average monthly revenue
        monthly_expenses: Average monthly expenses
        months: Number of months to simulate
        seasonal_factor: List of 12 monthly multipliers (e.g., [0.8, 0.9, 1.0, ...])
    
    Returns:
        Dictionary with cash flow simulation
    """
    if seasonal_factor is None:
        seasonal_factor = [1.0] * 12
    
    cash_flow = []
    balance = initial_cash
    min_balance = balance
    max_balance = balance
    
    for month in range(1, months + 1):
        # Apply seasonal factor (cycle through 12-month pattern)
        factor = seasonal_factor[(month - 1) % 12]
        adjusted_revenue = monthly_revenue * factor
        net_cash_flow = adjusted_revenue - monthly_expenses
        balance += net_cash_flow
        
        min_balance = min(min_balance, balance)
        max_balance = max(max_balance, balance)
        
        cash_flow.append({
            "month": month,
            "revenue": round(adjusted_revenue, 2),
            "expenses": round(monthly_expenses, 2),
            "net_cash_flow": round(net_cash_flow, 2),
            "closing_balance": round(balance, 2),
            "status": "Healthy" if balance > monthly_expenses else "Critical" if balance < 0 else "Warning"
        })
    
    months_negative = sum(1 for cf in cash_flow if cf["closing_balance"] < 0)
    
    return {
        "cash_flow": cash_flow,
        "final_balance": round(balance, 2),
        "min_balance": round(min_balance, 2),
        "max_balance": round(max_balance, 2),
        "months_negative": months_negative,
        "recommendation": f"Minimum balance: ₹{round(min_balance, 0):,}. " +
                         ("Maintain ₹{:,} buffer for seasonal low periods.".format(int(abs(min_balance))) if min_balance < 0 else "Cash flow is positive throughout.")
    }


if __name__ == "__main__":
    print("Testing Finance Calculator...\n")
    
    # Test 1: Break-even analysis
    print("=" * 60)
    print("TEST 1: Break-even Analysis")
    print("=" * 60)
    be = calculate_breakeven(
        fixed_costs=50000,
        variable_cost_per_unit=20,
        selling_price_per_unit=35
    )
    print(f"Break-even units: {be['breakeven_units']}")
    print(f"Break-even revenue: ₹{be['breakeven_revenue']:,.0f}")
    
    # Test 2: ROI calculation
    print("\n" + "=" * 60)
    print("TEST 2: ROI Calculation")
    print("=" * 60)
    roi = calculate_roi(
        initial_investment=300000,
        monthly_profit=25000,
        time_period_months=12
    )
    print(f"ROI: {roi['roi']}%")
    print(f"Payback: {roi['payback_period_years']} years")
    
    # Test 3: Loan EMI
    print("\n" + "=" * 60)
    print("TEST 3: Loan EMI")
    print("=" * 60)
    emi = calculate_loan_emi(
        principal=400000,
        annual_interest_rate=10.5,
        tenure_months=36
    )
    print(f"Monthly EMI: ₹{emi['emi']:,.0f}")
    print(f"Total interest: ₹{emi['total_interest']:,.0f}")