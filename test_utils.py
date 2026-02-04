# test_utils.py
"""
Test unitari per il modulo utils.py
Esegui con: python -m pytest test_utils.py
"""

import pytest
from utils import (
    validate_percentage_sum,
    format_currency,
    format_percentage,
    safe_division,
    calculate_weighted_average,
    validate_isin,
    group_by_threshold,
    get_color_for_value,
    calculate_portfolio_metrics
)


class TestValidatePercentageSum:
    """Test per la funzione validate_percentage_sum"""
    
    def test_valid_sum_below_100(self):
        is_valid, total, message = validate_percentage_sum([30.0, 40.0, 20.0])
        assert is_valid == True
        assert total == 90.0
        assert message == "OK"
    
    def test_valid_sum_exactly_100(self):
        is_valid, total, message = validate_percentage_sum([50.0, 30.0, 20.0])
        assert is_valid == True
        assert total == 100.0
    
    def test_invalid_sum_over_100(self):
        is_valid, total, message = validate_percentage_sum([60.0, 50.0, 20.0])
        assert is_valid == False
        assert total == 130.0
        assert "supera" in message.lower()
    
    def test_negative_values(self):
        is_valid, total, message = validate_percentage_sum([50.0, -30.0, 20.0])
        assert is_valid == False
        assert total == 40.0
        assert "negativi" in message.lower()
    
    def test_empty_list(self):
        is_valid, total, message = validate_percentage_sum([])
        assert is_valid == True
        assert total == 0.0
    
    def test_custom_max_sum(self):
        is_valid, total, message = validate_percentage_sum([30.0, 40.0], max_sum=50.0)
        assert is_valid == False


class TestFormatCurrency:
    """Test per la funzione format_currency"""
    
    def test_basic_formatting(self):
        result = format_currency(1234.56)
        assert "€" in result
        assert "1,234.56" in result or "1.234,56" in result  # Dipende dalla locale
    
    def test_custom_symbol(self):
        result = format_currency(100.0, symbol="$")
        assert "$" in result
        assert "€" not in result
    
    def test_custom_decimals(self):
        result = format_currency(123.456, decimals=3)
        assert ".456" in result or ",456" in result
    
    def test_zero_value(self):
        result = format_currency(0.0)
        assert "€" in result
        assert "0.00" in result or "0,00" in result


class TestFormatPercentage:
    """Test per la funzione format_percentage"""
    
    def test_basic_formatting(self):
        result = format_percentage(12.34)
        assert "12.34%" in result or "12,34%" in result
    
    def test_with_sign_positive(self):
        result = format_percentage(5.0, include_sign=True)
        assert "+" in result
        assert "5.00%" in result or "5,00%" in result
    
    def test_with_sign_negative(self):
        result = format_percentage(-5.0, include_sign=True)
        assert "+" not in result
        assert "-5" in result
    
    def test_custom_decimals(self):
        result = format_percentage(12.345, decimals=1)
        assert "12.3%" in result or "12,3%" in result


class TestSafeDivision:
    """Test per la funzione safe_division"""
    
    def test_normal_division(self):
        result = safe_division(10, 2)
        assert result == 5.0
    
    def test_division_by_zero(self):
        result = safe_division(10, 0)
        assert result == 0.0
    
    def test_custom_default(self):
        result = safe_division(10, 0, default=999)
        assert result == 999
    
    def test_float_division(self):
        result = safe_division(10.5, 2.5)
        assert result == 4.2
    
    def test_none_values(self):
        result = safe_division(None, 10)
        assert result == 0.0


class TestCalculateWeightedAverage:
    """Test per la funzione calculate_weighted_average"""
    
    def test_basic_weighted_average(self):
        values = [10, 20, 30]
        weights = [1, 2, 3]
        result = calculate_weighted_average(values, weights)
        expected = (10*1 + 20*2 + 30*3) / (1+2+3)  # 23.33
        assert abs(result - expected) < 0.01
    
    def test_equal_weights(self):
        values = [10, 20, 30]
        weights = [1, 1, 1]
        result = calculate_weighted_average(values, weights)
        assert result == 20.0
    
    def test_empty_lists(self):
        result = calculate_weighted_average([], [])
        assert result == 0.0
    
    def test_mismatched_lengths(self):
        result = calculate_weighted_average([10, 20], [1, 2, 3])
        assert result == 0.0
    
    def test_zero_weights(self):
        result = calculate_weighted_average([10, 20, 30], [0, 0, 0])
        assert result == 0.0


class TestValidateIsin:
    """Test per la funzione validate_isin"""
    
    def test_valid_isin(self):
        is_valid, message = validate_isin("US0378331005")
        assert is_valid == True
        assert "valido" in message.lower()
    
    def test_invalid_length(self):
        is_valid, message = validate_isin("US037833")
        assert is_valid == False
        assert "12 caratteri" in message
    
    def test_invalid_country_code(self):
        is_valid, message = validate_isin("1S0378331005")
        assert is_valid == False
        assert "lettere" in message.lower()
    
    def test_empty_isin(self):
        is_valid, message = validate_isin("")
        assert is_valid == False
        assert "vuoto" in message.lower()
    
    def test_case_insensitive(self):
        is_valid, message = validate_isin("us0378331005")
        assert is_valid == True


class TestGroupByThreshold:
    """Test per la funzione group_by_threshold"""
    
    def test_basic_grouping(self):
        items = {"A": 10, "B": 3, "C": 2, "D": 1}
        result = group_by_threshold(items, threshold=5)
        assert "A" in result
        assert result["A"] == 10
        assert "Altri" in result
        assert result["Altri"] == 6  # 3+2+1
    
    def test_no_grouping_needed(self):
        items = {"A": 10, "B": 8, "C": 7}
        result = group_by_threshold(items, threshold=5)
        assert len(result) == 3
        assert "Altri" not in result
    
    def test_custom_group_name(self):
        items = {"A": 10, "B": 2}
        result = group_by_threshold(items, threshold=5, group_name="Other")
        assert "Other" in result
        assert "Altri" not in result
    
    def test_empty_dict(self):
        result = group_by_threshold({}, threshold=5)
        assert result == {}


class TestGetColorForValue:
    """Test per la funzione get_color_for_value"""
    
    def test_positive_value(self):
        color = get_color_for_value(10.5)
        assert color == "#00d100"
    
    def test_negative_value(self):
        color = get_color_for_value(-10.5)
        assert color == "#ff0000"
    
    def test_zero_value(self):
        color = get_color_for_value(0)
        assert color == "#00d100"  # Zero è considerato positivo
    
    def test_custom_colors(self):
        color = get_color_for_value(5, positive_color="#00FF00", negative_color="#FF0000")
        assert color == "#00FF00"


class TestCalculatePortfolioMetrics:
    """Test per la funzione calculate_portfolio_metrics"""
    
    def test_profit_scenario(self):
        metrics = calculate_portfolio_metrics(total_value=12000, invested_value=10000)
        assert metrics['pnl'] == 2000
        assert metrics['pnl_percentage'] == 20.0
        assert metrics['is_profit'] == True
    
    def test_loss_scenario(self):
        metrics = calculate_portfolio_metrics(total_value=8000, invested_value=10000)
        assert metrics['pnl'] == -2000
        assert metrics['pnl_percentage'] == -20.0
        assert metrics['is_profit'] == False
    
    def test_break_even(self):
        metrics = calculate_portfolio_metrics(total_value=10000, invested_value=10000)
        assert metrics['pnl'] == 0
        assert metrics['pnl_percentage'] == 0.0
        assert metrics['is_profit'] == True
    
    def test_zero_investment(self):
        metrics = calculate_portfolio_metrics(total_value=1000, invested_value=0)
        assert metrics['pnl_percentage'] == 0  # Safe division returns default


# Test di integrazione per funzioni multiple
class TestIntegration:
    """Test di integrazione tra diverse funzioni"""
    
    def test_portfolio_calculation_workflow(self):
        # Simula calcolo metriche portafoglio
        total = 50000
        invested = 45000
        
        metrics = calculate_portfolio_metrics(total, invested)
        assert metrics['is_profit'] == True
        
        pnl_formatted = format_currency(metrics['pnl'])
        assert "€" in pnl_formatted
        
        pnl_pct_formatted = format_percentage(metrics['pnl_percentage'], include_sign=True)
        assert "+" in pnl_pct_formatted
    
    def test_allocation_validation_workflow(self):
        # Simula validazione allocazioni
        allocations = [35.0, 25.0, 20.0, 15.0]
        is_valid, total, message = validate_percentage_sum(allocations)
        
        assert is_valid == True
        assert total == 95.0
        
        formatted = format_percentage(total, decimals=1)
        assert "95" in formatted


if __name__ == "__main__":
    # Esegui i test
    pytest.main([__file__, "-v"])