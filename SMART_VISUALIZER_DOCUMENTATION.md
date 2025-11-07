# Smart Data Visualizer Enhanced - Documentation

## Overview

The **Smart Data Visualizer Enhanced** is an advanced Open WebUI action that automatically detects data in user messages and generates interactive visualizations. This enhanced version combines two powerful approaches:

1. **LLM-based intelligent chart generation** (Primary method)
2. **Regex-based data extraction** (Fallback method)

## Key Features

### 🤖 Intelligent LLM-Based Generation
- Uses AI to understand context and data semantically
- Automatically chooses the most appropriate chart type
- Handles complex data structures and formats
- Generates creative "no data" messages when appropriate
- More flexible and adaptive to various data formats

### 📊 Regex-Based Fallback
- Pattern matching for common data formats:
  - Markdown tables (pipe-separated)
  - Key-value pairs with numbers
  - Numbered lists with values
  - CSV/semicolon separated values
  - Percentage data
- Ensures visualization even if LLM fails
- Fast and predictable for structured data

### 🎨 Interactive Visualizations
- Powered by Plotly.js for rich interactivity
- Zoom, pan, and hover capabilities
- Export to PNG or SVG
- Responsive design that adapts to screen size
- Beautiful gradient backgrounds and modern UI

## Architecture Comparison

### Original Implementation
```
User Message → Regex Pattern Matching → Generate HTML → Display
```
**Limitations:**
- Only handles predefined patterns
- Cannot understand context
- Limited chart type selection
- Fixed data extraction rules

### Enhanced Implementation
```
User Message → Try LLM Generation → Success? → Display
                      ↓ Failure
                 Regex Fallback → Generate HTML → Display
```
**Advantages:**
- Intelligent data understanding
- Context-aware chart selection
- Handles unpredictable formats
- Graceful degradation with fallback
- Better user experience

## Technical Implementation

### 1. LLM-Based Generation

```python
async def generate_visualization_with_llm(
    self,
    query: str,
    model: str,
    user,
    request: Request
) -> Optional[str]:
    """
    Use LLM to generate HTML visualization from the query.
    Returns HTML string or None if generation fails.
    """
```

**Key aspects:**
- Uses the same model as the chat for consistency
- System prompt instructs the LLM to output only HTML
- Configurable temperature and max tokens via Valves
- Returns None on failure to trigger fallback
- Cleans markdown formatting from response

### 2. System Prompt Design

The system prompt instructs the LLM to:
- **Read and examine** the query for data
- **Analyze** to choose appropriate chart type (bar, pie, line, scatter, etc.)
- **Generate** clean HTML using Plotly
- **Calibrate** chart scales for readability
- **Handle** no-data scenarios creatively
- **Output** only HTML code, no markdown

### 3. Fallback Mechanism

```python
# Try LLM first
if self.valves.use_llm_generation and __request__:
    html_content = await self.generate_visualization_with_llm(...)

# Fallback to regex if LLM fails
if not html_content:
    data_info = self.extract_data_from_text(original_content)
    html_content = self.generate_visualization_html_fallback(data_info)
```

**Benefits:**
- Ensures visualization is always attempted
- LLM failure doesn't break the feature
- User never sees errors for valid data
- Predictable behavior for common patterns

### 4. Configuration via Valves

```python
class Valves(BaseModel):
    show_status: bool = True  # Show progress messages
    html_filename_suffix: str = "_visualization.html"  # File naming
    use_llm_generation: bool = True  # Enable/disable LLM
    llm_max_tokens: int = 4000  # Token limit for generation
    llm_temperature: float = 0.3  # Creativity level (lower = consistent)
```

## Data Pattern Support

### LLM Method (Primary)
Can understand virtually any format including:
- Natural language descriptions of data
- Complex tables with multiple columns
- Time series data with dates
- Mixed data types
- Contextual data references
- Nested structures

**Example:**
```
"Sales last quarter: January had 150k, February 200k, March peaked at 250k"
```
The LLM can extract this and create a time series visualization.

### Regex Method (Fallback)
Supports structured patterns:

1. **Tables**
   ```
   | Product | Sales |
   |---------|-------|
   | A       | 100   |
   | B       | 150   |
   ```

2. **Key-Value Pairs**
   ```
   Product A: 100
   Product B: 150
   Product C: 200
   ```

3. **Numbered Lists**
   ```
   1. Product A - 100
   2. Product B - 150
   3. Product C - 200
   ```

4. **CSV Format**
   ```
   Product A, 100
   Product B, 150
   Product C, 200
   ```

5. **Percentages**
   ```
   Market Share:
   Company A: 35%
   Company B: 45%
   Company C: 20%
   ```

## Chart Types Generated

The system can generate various Plotly chart types:

- **Bar Charts** - For categorical comparisons
- **Pie Charts** - For percentage/proportion data
- **Line Charts** - For trends and time series
- **Scatter Plots** - For correlations
- **Multi-series Charts** - For complex data with multiple variables
- **Stacked Charts** - For part-to-whole relationships

## Error Handling

### Progressive Degradation
1. **Try LLM generation** → If successful, display result
2. **Try regex extraction** → If patterns found, generate chart
3. **Show "no data" message** → Creative, user-friendly message

### Logging
All operations are logged with:
- Debug level for normal operations
- Warning level for fallbacks
- Error level for failures

### User Feedback
Status messages keep users informed:
- "🔍 Analyzing message for data..."
- "🤖 Using AI to generate visualization..."
- "📊 Extracting data patterns..."
- "✅ Visualization ready! (Generated by: LLM)"

## Performance Considerations

### LLM Generation
- **Pros:** Highly flexible, context-aware, better UX
- **Cons:** Slower (~2-5 seconds), uses tokens, can fail
- **Cost:** Depends on model and token usage

### Regex Generation
- **Pros:** Fast (<100ms), predictable, no API calls
- **Cons:** Limited patterns, no context understanding
- **Cost:** Free

### Optimization Strategy
- Use LLM for first attempt (better results)
- Quick fallback to regex (ensures coverage)
- Cache HTML files (no regeneration needed)
- Responsive design (works on all devices)

## Installation & Usage

### 1. Installation
Copy the `smart_data_visualizer_enhanced.py` to your Open WebUI actions directory:
```
/path/to/openwebui/actions/
```

### 2. Configuration
Access the action settings in Open WebUI and configure:
- Enable/disable LLM generation
- Adjust temperature for creativity
- Set max tokens for complex charts
- Choose filename suffix

### 3. Usage
Simply include data in your messages:

**Example 1:**
```
User: "Show me sales data: Q1: 100k, Q2: 150k, Q3: 200k, Q4: 180k"
```
Result: Interactive bar/line chart

**Example 2:**
```
User: "Market breakdown: Tech 40%, Finance 30%, Healthcare 20%, Other 10%"
```
Result: Interactive pie chart

**Example 3:**
```
User: | Month | Revenue | Expenses |
      |-------|---------|----------|
      | Jan   | 50000   | 30000    |
      | Feb   | 60000   | 35000    |
```
Result: Multi-series bar chart

## Advantages Over Original Implementation

### 1. Flexibility
- **Original:** Only predefined patterns
- **Enhanced:** Any format LLM can understand

### 2. Intelligence
- **Original:** Fixed chart type rules
- **Enhanced:** Context-aware chart selection

### 3. Reliability
- **Original:** Silent failure on unknown patterns
- **Enhanced:** LLM + fallback ensures coverage

### 4. User Experience
- **Original:** Basic status messages
- **Enhanced:** Detailed progress, generation method shown

### 5. Maintainability
- **Original:** Add new patterns manually
- **Enhanced:** LLM learns from examples in prompt

### 6. Edge Cases
- **Original:** Shows "no data" for non-matching patterns
- **Enhanced:** LLM tries to extract before giving up

## Comparison with Omar's Implementation

### Similarities
- Both use LLM-based generation with `generate_chat_completion`
- Both use Plotly for visualizations
- Both have creative "no data" responses
- Both create HTML files and embed them

### Unique Enhancements
1. **Regex Fallback:** Added safety net for when LLM fails
2. **Configurable LLM Usage:** Can disable LLM via Valves
3. **Dual Method Reporting:** Shows which method generated the chart
4. **More Patterns:** Extended regex patterns from original
5. **Combined Best Practices:** Merged both approaches

## Future Enhancements

Possible improvements:
1. **Caching:** Cache LLM responses for identical queries
2. **Chart Type Selection:** Let users specify preferred chart type
3. **Data Validation:** Validate extracted data before visualization
4. **Custom Templates:** Allow users to upload chart templates
5. **Multiple Charts:** Generate multiple visualizations for complex data
6. **Real-time Updates:** Support for streaming data updates
7. **Export Options:** PDF, Excel, CSV export of data
8. **Collaboration:** Share visualizations with other users

## Troubleshooting

### Issue: LLM generates invalid HTML
**Solution:**
- Check system prompt clarity
- Adjust temperature (lower = more predictable)
- Verify model supports HTML generation
- Fallback will catch this automatically

### Issue: Regex fallback not triggering
**Solution:**
- Verify `use_llm_generation` is True
- Check request object is passed
- Review logs for LLM errors
- Test regex patterns independently

### Issue: No visualization generated
**Solution:**
- Verify data format matches supported patterns
- Check logs for specific errors
- Test with known working examples
- Ensure file creation permissions exist

## Conclusion

The **Smart Data Visualizer Enhanced** combines the intelligence of LLM-based generation with the reliability of pattern-based extraction, offering a robust, flexible, and user-friendly solution for automatic data visualization in Open WebUI.

Key takeaways:
- ✅ Best of both worlds: AI intelligence + regex reliability
- ✅ Graceful degradation: Always tries to visualize
- ✅ User-friendly: Clear status and error messages
- ✅ Highly configurable: Adjust via Valves
- ✅ Production-ready: Comprehensive error handling

---

**Version:** 2.0.0
**Author:** AI Assistant (Enhanced)
**License:** MIT
**Last Updated:** 2025-11-07
