# Smart Data Visualizer Enhanced - Usage Examples

## Quick Start Guide

This guide provides practical examples of using the Smart Data Visualizer Enhanced action in Open WebUI.

---

## Example 1: Simple Sales Data

### Input
```
Our quarterly sales performance:
Q1: 125000
Q2: 150000
Q3: 175000
Q4: 200000
```

### What Happens
1. LLM analyzes the data structure
2. Identifies quarterly time series data
3. Generates an interactive line/bar chart
4. Shows trend over time

### Result
- **Chart Type:** Line or Bar Chart
- **X-axis:** Quarters (Q1, Q2, Q3, Q4)
- **Y-axis:** Sales values
- **Features:** Hover tooltips, zoom, pan, export

---

## Example 2: Market Share Distribution

### Input
```
Market share analysis:
- Company A: 35%
- Company B: 28%
- Company C: 22%
- Others: 15%
```

### What Happens
1. LLM detects percentage-based data
2. Recognizes part-to-whole relationship
3. Automatically chooses pie chart
4. Generates interactive visualization

### Result
- **Chart Type:** Pie Chart
- **Labels:** Company names
- **Values:** Percentages
- **Features:** Slice selection, legend, percentages on hover

---

## Example 3: Complex Table Data

### Input
```
Monthly Performance Report

| Month | Revenue | Expenses | Profit |
|-------|---------|----------|--------|
| Jan   | 50000   | 30000    | 20000  |
| Feb   | 60000   | 35000    | 25000  |
| Mar   | 70000   | 40000    | 30000  |
| Apr   | 65000   | 38000    | 27000  |
```

### What Happens
1. LLM recognizes multi-column table
2. Identifies numeric columns for visualization
3. Creates multi-series chart
4. Uses month as X-axis, multiple Y-series

### Result
- **Chart Type:** Multi-series Line/Bar Chart
- **X-axis:** Months
- **Y-series:** Revenue, Expenses, Profit (color-coded)
- **Features:** Legend, toggle series, hover details

---

## Example 4: Natural Language Data

### Input
```
Looking at our user growth, we started with 1000 users in January,
then grew to 1500 in February, jumped to 2200 in March, and
reached 3000 users by April. That's 3x growth!
```

### What Happens
1. LLM extracts data from natural language
2. Understands temporal sequence
3. Creates appropriate time series visualization
4. Handles conversational context

### Result
- **Chart Type:** Line Chart (growth trend)
- **X-axis:** Months extracted from text
- **Y-axis:** User counts
- **Features:** Growth visualization with trend line

---

## Example 5: Comparative Analysis

### Input
```
Product Comparison:

Product A:
- Price: $299
- Rating: 4.5
- Sales: 1200

Product B:
- Price: $399
- Rating: 4.8
- Sales: 800

Product C:
- Price: $249
- Rating: 4.2
- Sales: 1500
```

### What Happens
1. LLM identifies multi-dimensional data
2. Chooses appropriate chart for comparison
3. May create grouped bar chart or separate charts
4. Highlights key differences

### Result
- **Chart Type:** Grouped Bar Chart
- **Groups:** Products (A, B, C)
- **Series:** Price, Rating, Sales
- **Features:** Side-by-side comparison, color-coded

---

## Example 6: Geographic Data

### Input
```
Regional Sales Distribution:

North: 450000
South: 380000
East: 520000
West: 410000
```

### What Happens
1. LLM recognizes regional data
2. Selects bar chart for comparison
3. Sorts by value (optional)
4. Creates clean visualization

### Result
- **Chart Type:** Bar Chart
- **X-axis:** Regions
- **Y-axis:** Sales values
- **Features:** Sortable, color gradient

---

## Example 7: Time Series with Trend

### Input
```
Website Traffic Analysis:

Week 1: 15000 visitors
Week 2: 16500 visitors
Week 3: 18000 visitors
Week 4: 19200 visitors
Week 5: 21000 visitors
Week 6: 23500 visitors
```

### What Happens
1. LLM identifies sequential time data
2. Recognizes upward trend
3. Creates line chart with smooth curve
4. Highlights growth pattern

### Result
- **Chart Type:** Line Chart
- **X-axis:** Weeks
- **Y-axis:** Visitor count
- **Features:** Trend line, growth indicators

---

## Example 8: Budget Breakdown

### Input
```
Annual Budget Allocation:

Salaries: $500,000 (50%)
Operations: $200,000 (20%)
Marketing: $150,000 (15%)
R&D: $100,000 (10%)
Misc: $50,000 (5%)
```

### What Happens
1. LLM detects budget/allocation data
2. Recognizes percentage values
3. Creates pie or donut chart
4. Shows both amounts and percentages

### Result
- **Chart Type:** Pie Chart
- **Labels:** Budget categories
- **Values:** Amounts and percentages
- **Features:** Hover shows both values

---

## Example 9: Rating Distribution

### Input
```
Customer Satisfaction Survey Results:

5 stars: 450 responses
4 stars: 320 responses
3 stars: 150 responses
2 stars: 50 responses
1 star: 30 responses
```

### What Happens
1. LLM identifies rating/score data
2. Recognizes distribution pattern
3. Creates bar chart showing frequency
4. Highlights most common rating

### Result
- **Chart Type:** Bar Chart (vertical)
- **X-axis:** Star ratings
- **Y-axis:** Response count
- **Features:** Color gradient, highlights peak

---

## Example 10: Fallback Scenario

### Input
```
Product inventory update:
Item: Widget Pro
Status: In Stock
Location: Warehouse A
```

### What Happens
1. LLM attempts to find numeric data
2. Determines no chartable data present
3. **OR** Regex fallback finds no patterns
4. Shows creative "no data" message

### Result
- **Display:** Friendly "no data" message
- **Message:** "📊❌ No Data Detected"
- **Suggestion:** "Try including numbers, tables, or percentages!"
- **Style:** Colorful, animated, humorous

---

## Advanced Examples

### Example 11: Multi-Dimensional Analysis

**Input:**
```
Product Performance Matrix:

Category: Electronics
- Laptops: Sales 1200, Returns 45, Satisfaction 4.5
- Phones: Sales 2500, Returns 120, Satisfaction 4.2
- Tablets: Sales 800, Returns 30, Satisfaction 4.7

Category: Accessories
- Cases: Sales 3500, Returns 200, Satisfaction 4.0
- Chargers: Sales 2200, Returns 150, Satisfaction 3.8
```

**Result:** Complex grouped/stacked chart with multiple dimensions

---

### Example 12: Correlation Data

**Input:**
```
Ad Spend vs Sales Analysis:

January: $5000 spend, $50000 sales
February: $7000 spend, $65000 sales
March: $10000 spend, $85000 sales
April: $12000 spend, $95000 sales
```

**Result:** Scatter plot showing correlation between spend and sales

---

### Example 13: Year-over-Year Comparison

**Input:**
```
Revenue Comparison:

2022:
Q1: 100k, Q2: 120k, Q3: 140k, Q4: 160k

2023:
Q1: 115k, Q2: 140k, Q3: 165k, Q4: 190k
```

**Result:** Multi-series line chart comparing both years

---

## Best Practices

### 1. Include Clear Labels
✅ **Good:**
```
Sales by Region:
North: 450000
South: 380000
```

❌ **Bad:**
```
450000
380000
```

### 2. Provide Context
✅ **Good:**
```
Monthly revenue for 2023:
Jan: 50k, Feb: 60k, Mar: 70k
```

❌ **Bad:**
```
50, 60, 70
```

### 3. Use Consistent Formatting
✅ **Good:**
```
Product A: 100
Product B: 150
Product C: 200
```

❌ **Bad:**
```
Product A: 100
B - 150
ProductC 200
```

### 4. Include Units When Relevant
✅ **Good:**
```
Revenue: $50,000
Expenses: $30,000
```

❌ **Bad:**
```
Revenue: 50000
Expenses: 30000
```

---

## Troubleshooting Examples

### Issue: No Chart Generated

**Problem Input:**
```
We need to increase sales next quarter.
```

**Why:** No numeric data to visualize

**Solution:**
```
Sales targets for next quarter:
Q1: 150000
Q2: 175000
Q3: 200000
```

---

### Issue: Wrong Chart Type

**Problem:** Expected pie chart but got bar chart

**Reason:** LLM or regex chose based on data structure

**Solution:** Be explicit about proportions:
```
Market share (total 100%):
Company A: 35%
Company B: 30%
Company C: 35%
```

---

### Issue: Missing Data Points

**Problem Input:**
```
Sales were great in Q1 and Q3, but Q2 was slow.
```

**Why:** Missing specific values

**Solution:**
```
Quarterly sales:
Q1: 100000 (great)
Q2: 75000 (slow)
Q3: 120000 (great)
```

---

## Testing Your Data

### Quick Test Format

Use this template to test if your data will visualize:

```
Data Title: [Describe your data]

[Label 1]: [Value 1]
[Label 2]: [Value 2]
[Label 3]: [Value 3]
...

Expected chart type: [bar/pie/line/scatter]
```

### Example Test
```
Data Title: Team Performance Scores

Team Alpha: 92
Team Beta: 88
Team Gamma: 95
Team Delta: 85

Expected chart type: bar chart
```

---

## Configuration Examples

### Enable LLM Generation (Default)
```python
valves.use_llm_generation = True  # Try AI first
valves.llm_temperature = 0.3      # Consistent results
valves.llm_max_tokens = 4000      # Large charts
```

### Disable LLM (Regex Only)
```python
valves.use_llm_generation = False  # Use regex patterns only
# Faster, free, but less flexible
```

### Balanced Settings
```python
valves.use_llm_generation = True   # Try AI first
valves.llm_temperature = 0.2       # Very consistent
valves.llm_max_tokens = 2000       # Moderate complexity
```

---

## Export Examples

Once a chart is generated, users can:

### 1. Save as PNG
- Click "💾 Save as PNG" button
- High-resolution (1200x800) image
- Suitable for presentations

### 2. Save as SVG
- Click "📊 Save as SVG" button
- Vector format (scales infinitely)
- Suitable for print/design

### 3. Interactive Features
- Zoom: Click and drag to zoom
- Pan: Shift + drag to pan
- Reset: Double-click to reset view
- Hover: See exact values

---

## Common Patterns Reference

### Pattern 1: Key-Value with Colon
```
Label: Value
Product A: 100
Product B: 150
```

### Pattern 2: Numbered List
```
1. Product A - 100
2. Product B - 150
3. Product C - 200
```

### Pattern 3: Comma Separated
```
Product A, 100
Product B, 150
Product C, 200
```

### Pattern 4: Markdown Table
```
| Label | Value |
|-------|-------|
| A     | 100   |
| B     | 150   |
```

### Pattern 5: Percentage
```
Product A: 40%
Product B: 35%
Product C: 25%
```

---

## Conclusion

The Smart Data Visualizer Enhanced can handle a wide variety of data formats and automatically generates appropriate visualizations. For best results:

1. ✅ Include clear labels and values
2. ✅ Provide context about your data
3. ✅ Use consistent formatting
4. ✅ Include units when relevant
5. ✅ Test with sample data first

---

**Need Help?**
- Check logs for generation method used (LLM or Regex)
- Try simplifying your data format
- Ensure numeric values are present
- Review error messages for clues

**Version:** 2.0.0
**Last Updated:** 2025-11-07
