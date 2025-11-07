"""
title: Smart Data Visualizer Enhanced
author: AI Assistant (Enhanced)
author_url: https://github.com/open-webui
version: 2.0.0
required_open_webui_version: 0.5.0
icon_url: data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiPjxsaW5lIHgxPSIxOCIgeTE9IjIwIiB4Mj0iMTgiIHkyPSIxMCI+PC9saW5lPjxsaW5lIHgxPSIxMiIgeTE9IjIwIiB4Mj0iMTIiIHkyPSI0Ij48L2xpbmU+PGxpbmUgeDE9IjYiIHkxPSIyMCIgeDI9IjYiIHkyPSIxNCI+PC9saW5lPjwvc3ZnPg==

Enhanced version that combines:
1. LLM-based intelligent chart generation (primary method)
2. Regex-based data extraction (fallback method)
3. Comprehensive error handling
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import os
from open_webui.models.files import Files
from open_webui.utils.chat import generate_chat_completion
from open_webui.models.users import Users
import uuid
import logging
import re
import time
from fastapi import Request

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# System prompt for LLM-based chart generation
SYSTEM_PROMPT_BUILD_CHARTS = """
Objective:
Your goal is to read the query, extract the data, choose the appropriate chart to present the data, and produce the HTML to display it.

Steps:
1. Read and Examine the Query:
   - Understand the user's question and identify the data provided.
2. Analyze the Data:
   - Examine the data in the query to determine the appropriate chart type (e.g., bar chart, pie chart, line chart, scatter plot, time series) for effective visualization.
3. Generate HTML:
   - Create the HTML code to present the data using the selected chart format with Plotly.
4. Handle No Data Situations:
   - If there is no data in the query or the data cannot be presented as a chart, generate a creative HTML response indicating that the data cannot be visualized.
5. Calibrate the chart scale based on the data:
   - Based on the data, make the scale of the chart as readable as possible.

Key Considerations:
- Your output should ONLY include HTML code, without any additional text or markdown formatting.
- Generate only HTML. Do not include any additional words, explanations, or markdown code blocks.
- Remove any non-alphanumeric characters from labels that might break the visualization.
- Calibrate the chart scale and layout for optimal readability.
- Use Plotly for interactive visualizations with zoom, pan, and download capabilities.
- Generate only HTML code, nothing else.

Example 1 (Bar Chart):
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Interactive Chart</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {
            margin: 0;
            padding: 20px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 2rem;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }
        #chart {
            width: 100%;
            height: 600px;
        }
        .controls {
            margin-top: 20px;
            text-align: center;
        }
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            margin: 0 10px;
            transition: transform 0.2s;
        }
        button:hover {
            transform: translateY(-2px);
        }
    </style>
</head>
<body>
    <div class="container">
        <div id="chart"></div>
        <div class="controls">
            <button onclick="Plotly.downloadImage('chart', {format: 'png', width: 1200, height: 800, filename: 'visualization'})">💾 Save as PNG</button>
            <button onclick="Plotly.downloadImage('chart', {format: 'svg', width: 1200, height: 800, filename: 'visualization'})">📊 Save as SVG</button>
        </div>
    </div>
    <script>
        var data = [{
            x: ['Category 1', 'Category 2', 'Category 3'],
            y: [20, 14, 23],
            type: 'bar',
            marker: {
                color: 'rgb(49,130,189)'
            }
        }];
        var layout = {
            title: 'Interactive Bar Chart',
            showlegend: true,
            hovermode: 'closest',
            autosize: true,
            margin: {l: 60, r: 30, t: 60, b: 60}
        };
        var config = {
            responsive: true,
            displayModeBar: true,
            displaylogo: false
        };
        Plotly.newPlot('chart', data, layout, config);
        window.addEventListener('resize', function() {
            Plotly.Plots.resize('chart');
        });
    </script>
</body>
</html>

Example 2 (Multi-series Chart):
<!DOCTYPE html>
<html>
<head>
    <title>Data Visualization</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {
            margin: 0;
            padding: 20px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 2rem;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }
        #myChart {
            width: 100%;
            height: 600px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div id="myChart"></div>
    </div>
    <script>
        var data = [{
            x: ["Ingénieur Système", "Solution Analyst", "Ingénieur d'études", "Squad Leader"],
            y: [5, 3, 2, 1],
            type: "bar",
            marker: {
                color: "rgb(49,130,189)"
            }
        }];
        var layout = {
            title: "Collaborateurs par Métier",
            xaxis: {title: "Métier/Fonction"},
            yaxis: {title: "Nombre"},
            autosize: true
        };
        var config = {responsive: true, displayModeBar: true, displaylogo: false};
        Plotly.newPlot("myChart", data, layout, config);
    </script>
</body>
</html>

Example 3 (No Data):
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>No Data Found</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .container {
            text-align: center;
            background: white;
            padding: 3rem;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 500px;
        }
        .emoji {
            font-size: 5rem;
            margin-bottom: 1rem;
            animation: bounce 2s infinite;
        }
        @keyframes bounce {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-20px); }
        }
        h1 {
            color: #667eea;
            margin-bottom: 1rem;
        }
        p {
            color: #666;
            font-size: 1.1rem;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="emoji">📊❌</div>
        <h1>No Data Detected</h1>
        <p>We couldn't find chartable data in your message.</p>
        <p>💡 Try including numbers, tables, percentages, or key-value pairs!</p>
    </div>
</body>
</html>

Remember: Output ONLY the HTML code, no markdown formatting or additional text.
"""

USER_PROMPT_GENERATE_HTML = """
Given this query: {Query}

Analyze the data and generate the necessary HTML code to visualize it as an appropriate chart using Plotly.
Remember to output ONLY the HTML code, nothing else.
"""


class FileData(BaseModel):
    id: str
    filename: str
    meta: Dict[str, Any]
    path: str


class Action:
    class Valves(BaseModel):
        show_status: bool = Field(
            default=True,
            description="Show status of the action."
        )
        html_filename_suffix: str = Field(
            default="_visualization.html",
            description="Suffix for the generated HTML file.",
        )
        use_llm_generation: bool = Field(
            default=True,
            description="Use LLM for intelligent chart generation. Falls back to regex if False or on error.",
        )
        llm_max_tokens: int = Field(
            default=4000,
            description="Maximum tokens for LLM generation.",
        )
        llm_temperature: float = Field(
            default=0.3,
            description="Temperature for LLM generation (lower = more consistent).",
        )

    def __init__(self):
        self.valves = self.Valves()

    def extract_data_from_text(self, text: str) -> Dict[str, Any]:
        """
        Extract tabular or numerical data from text content using regex patterns.
        This serves as a fallback method when LLM generation fails.
        Returns a dictionary with data type and extracted information.
        """
        data_result = {
            "has_data": False,
            "data_type": None,
            "data": None,
            "labels": [],
            "values": []
        }

        # Pattern 1: Detect tables with pipes or tabs
        table_pattern = r'(\|[^\n]+\|)|(\t[^\n]+\t)'
        if re.search(table_pattern, text):
            data_result["has_data"] = True
            data_result["data_type"] = "table"
            data_result["data"] = self._parse_table(text)
            return data_result

        # Pattern 2: Detect key-value pairs with numbers (e.g., "Category: 100")
        kv_pattern = r'([A-Za-z\s]+):\s*(\d+\.?\d*)'
        matches = re.findall(kv_pattern, text)
        if len(matches) >= 2:
            data_result["has_data"] = True
            data_result["data_type"] = "key_value"
            data_result["labels"] = [m[0].strip() for m in matches]
            data_result["values"] = [float(m[1]) for m in matches]
            return data_result

        # Pattern 3: Detect numbered lists with values
        list_pattern = r'(\d+[\.\)]\s*)([A-Za-z\s]+)[\s:-]*(\d+\.?\d*)'
        matches = re.findall(list_pattern, text)
        if len(matches) >= 2:
            data_result["has_data"] = True
            data_result["data_type"] = "numbered_list"
            data_result["labels"] = [m[1].strip() for m in matches]
            data_result["values"] = [float(m[2]) for m in matches]
            return data_result

        # Pattern 4: Detect comma/semicolon separated values
        csv_pattern = r'([A-Za-z\s]+)[,;]\s*(\d+\.?\d*)'
        matches = re.findall(csv_pattern, text)
        if len(matches) >= 3:
            data_result["has_data"] = True
            data_result["data_type"] = "csv"
            data_result["labels"] = [m[0].strip() for m in matches]
            data_result["values"] = [float(m[1]) for m in matches]
            return data_result

        # Pattern 5: Detect percentage data
        percent_pattern = r'([A-Za-z\s]+)[\s:-]*(\d+\.?\d*)%'
        matches = re.findall(percent_pattern, text)
        if len(matches) >= 2:
            data_result["has_data"] = True
            data_result["data_type"] = "percentage"
            data_result["labels"] = [m[0].strip() for m in matches]
            data_result["values"] = [float(m[1]) for m in matches]
            return data_result

        return data_result

    def _parse_table(self, text: str) -> Dict[str, Any]:
        """Parse markdown-style tables"""
        lines = text.strip().split('\n')
        table_data = {"headers": [], "rows": []}

        for line in lines:
            if '|' in line:
                cells = [cell.strip() for cell in line.split('|') if cell.strip()]
                if cells and not all(c.replace('-', '').strip() == '' for c in cells):
                    if not table_data["headers"]:
                        table_data["headers"] = cells
                    else:
                        table_data["rows"].append(cells)

        return table_data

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
        try:
            logger.debug(f"Generating visualization with LLM using model: {model}")

            # Create message body for chart generation
            chart_generation_body = {
                "model": model,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT_BUILD_CHARTS},
                    {
                        "role": "user",
                        "content": USER_PROMPT_GENERATE_HTML.format(Query=query),
                    },
                ],
                "stream": False,
                "max_tokens": self.valves.llm_max_tokens,
                "temperature": self.valves.llm_temperature,
            }

            # Generate the HTML using the LLM
            response = await generate_chat_completion(
                request, chart_generation_body, user
            )

            # Extract HTML content from response
            if isinstance(response, dict) and "choices" in response:
                html_content = response["choices"][0]["message"]["content"]
            else:
                html_content = str(response)

            # Clean up the HTML (remove markdown code blocks if present)
            html_content = html_content.strip()
            if html_content.startswith("```html"):
                html_content = html_content[7:]
            elif html_content.startswith("```"):
                html_content = html_content[3:]
            if html_content.endswith("```"):
                html_content = html_content[:-3]
            html_content = html_content.strip()

            # Validate that we got HTML
            if not html_content.lower().startswith("<!doctype") and not html_content.lower().startswith("<html"):
                logger.warning("LLM response doesn't look like valid HTML")
                return None

            logger.debug("Successfully generated HTML with LLM")
            return html_content

        except Exception as e:
            logger.error(f"LLM generation failed: {str(e)}")
            return None

    def generate_visualization_html_fallback(self, data_info: Dict[str, Any]) -> str:
        """
        Generate HTML visualization using regex-extracted data (fallback method).
        """
        if not data_info["has_data"]:
            return self._generate_no_data_html()

        # Determine chart type based on data
        chart_type = self._determine_chart_type(data_info)

        if data_info["data_type"] == "table" and data_info["data"]:
            return self._generate_table_chart(data_info["data"], chart_type)
        else:
            return self._generate_simple_chart(
                data_info["labels"],
                data_info["values"],
                chart_type,
                data_info["data_type"]
            )

    def _determine_chart_type(self, data_info: Dict[str, Any]) -> str:
        """Determine the best chart type based on data characteristics"""
        if data_info["data_type"] == "percentage":
            return "pie"
        elif data_info["data_type"] == "table":
            return "bar"
        elif len(data_info["values"]) <= 5:
            return "bar"
        else:
            return "line"

    def _generate_no_data_html(self) -> str:
        """Generate HTML for when no data is found"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>No Data Found</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .container {
            text-align: center;
            background: white;
            padding: 3rem;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 500px;
        }
        .emoji {
            font-size: 5rem;
            margin-bottom: 1rem;
            animation: bounce 2s infinite;
        }
        @keyframes bounce {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-20px); }
        }
        h1 {
            color: #667eea;
            margin-bottom: 1rem;
        }
        p {
            color: #666;
            font-size: 1.1rem;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="emoji">📊❌</div>
        <h1>No Data Detected</h1>
        <p>The message doesn't contain data suitable for visualization.</p>
        <p>💡 Try including data with numbers, tables, percentages, or key-value pairs!</p>
    </div>
</body>
</html>
"""

    def _generate_table_chart(self, table_data: Dict[str, Any], chart_type: str) -> str:
        """Generate chart from table data"""
        import json

        headers = table_data.get("headers", [])
        rows = table_data.get("rows", [])

        if not headers or not rows:
            return self._generate_no_data_html()

        # Try to extract numeric columns
        numeric_cols = []
        for i, header in enumerate(headers):
            try:
                values = [float(row[i]) for row in rows if i < len(row)]
                if values:
                    numeric_cols.append((i, header, values))
            except (ValueError, IndexError):
                continue

        if not numeric_cols:
            return self._generate_no_data_html()

        # Use first column as labels
        labels = []
        try:
            labels = [row[0] for row in rows if row]
        except IndexError:
            labels = [f"Row {i+1}" for i in range(len(rows))]

        # Create traces for each numeric column
        traces = []
        for col_idx, col_name, col_values in numeric_cols:
            traces.append({
                "x": labels,
                "y": col_values,
                "name": col_name,
                "type": chart_type
            })

        return self._generate_plotly_html(traces, "Data Visualization from Table")

    def _generate_simple_chart(self, labels: list, values: list, chart_type: str, data_type: str) -> str:
        """Generate chart from simple label-value pairs"""
        if not labels or not values or len(labels) != len(values):
            return self._generate_no_data_html()

        traces = [{
            "labels": labels if chart_type == "pie" else None,
            "x": None if chart_type == "pie" else labels,
            "y": None if chart_type == "pie" else values,
            "values": values if chart_type == "pie" else None,
            "type": chart_type,
            "marker": {
                "color": "rgb(49,130,189)" if chart_type != "pie" else None
            }
        }]

        title = f"Data Visualization ({data_type.replace('_', ' ').title()})"
        return self._generate_plotly_html(traces, title)

    def _generate_plotly_html(self, traces: list, title: str) -> str:
        """Generate HTML with Plotly chart"""
        import json

        traces_json = json.dumps(traces)

        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 20px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 2rem;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }}
        #chart {{
            width: 100%;
            height: 600px;
        }}
        .controls {{
            margin-top: 20px;
            text-align: center;
        }}
        button {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            margin: 0 10px;
            transition: transform 0.2s;
        }}
        button:hover {{
            transform: translateY(-2px);
        }}
        h1 {{
            text-align: center;
            color: #333;
            margin-bottom: 2rem;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{title}</h1>
        <div id="chart"></div>
        <div class="controls">
            <button onclick="Plotly.downloadImage('chart', {{format: 'png', width: 1200, height: 800, filename: 'visualization'}})">💾 Save as PNG</button>
            <button onclick="Plotly.downloadImage('chart', {{format: 'svg', width: 1200, height: 800, filename: 'visualization'}})">📊 Save as SVG</button>
        </div>
    </div>

    <script>
        var data = {traces_json};
        var layout = {{
            title: '',
            showlegend: data.length > 1,
            hovermode: 'closest',
            autosize: true,
            margin: {{l: 60, r: 30, t: 30, b: 60}},
            font: {{family: 'Segoe UI, Tahoma, Geneva, Verdana, sans-serif', size: 12}}
        }};
        var config = {{responsive: true, displayModeBar: true, displaylogo: false}};
        Plotly.newPlot('chart', data, layout, config);
        window.addEventListener('resize', function() {{
            Plotly.Plots.resize('chart');
        }});
    </script>
</body>
</html>
"""

    def create_or_get_file(self, user_id: str, html_content: str) -> str:
        """Create a new HTML file with the visualization"""
        filename = str(int(time.time() * 1000)) + self.valves.html_filename_suffix
        directory = "action_embed"

        logger.debug(f"Creating visualization file: {filename}")

        # Create the file
        base_path = os.path.join("uploads", directory, user_id)
        os.makedirs(base_path, exist_ok=True)
        file_path = os.path.join(base_path, filename)

        logger.debug(f"Creating new file at: {file_path}")

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        file_id = str(uuid.uuid4())
        meta = {
            "source": file_path,
            "title": "Data Visualization",
            "content_type": "text/html",
            "size": os.path.getsize(file_path),
            "path": file_path,
        }

        # Create a new file entry
        file_data = FileData(
            id=file_id,
            filename=f"{directory}/{user_id}/{filename}",
            meta=meta,
            path=file_path,
        )
        new_file = Files.insert_new_file(user_id, file_data)
        logger.debug(f"New file created with ID: {new_file.id}")
        return new_file.id

    async def action(
        self,
        body: dict,
        __user__=None,
        __event_emitter__=None,
        __event_call__=None,
        __request__: Request = None,
    ) -> Optional[dict]:
        """
        Main action method that processes the message and creates visualization.
        Uses LLM for intelligent chart generation with regex fallback.
        """
        logger.debug(f"Smart Data Visualizer Enhanced action started")

        if not __event_emitter__:
            return body

        await __event_emitter__({
            "type": "status",
            "data": {
                "description": "🔍 Analyzing message for data...",
                "done": False,
            },
        })

        try:
            # Get the last message content
            original_content = body["messages"][-1]["content"]
            html_content = None
            generation_method = "unknown"

            # Try LLM-based generation first if enabled
            if self.valves.use_llm_generation and __request__:
                await __event_emitter__({
                    "type": "status",
                    "data": {
                        "description": "🤖 Using AI to generate visualization...",
                        "done": False,
                    },
                })

                user = Users.get_user_by_id(__user__["id"])
                model = body.get("model")

                html_content = await self.generate_visualization_with_llm(
                    original_content,
                    model,
                    user,
                    __request__
                )

                if html_content:
                    generation_method = "llm"
                    logger.info("Successfully generated visualization using LLM")

            # Fallback to regex-based extraction if LLM fails or is disabled
            if not html_content:
                await __event_emitter__({
                    "type": "status",
                    "data": {
                        "description": "📊 Extracting data patterns...",
                        "done": False,
                    },
                })

                logger.info("Falling back to regex-based data extraction")
                data_info = self.extract_data_from_text(original_content)
                html_content = self.generate_visualization_html_fallback(data_info)
                generation_method = "regex"

            # Create file and get ID
            user_id = __user__["id"]
            file_id = self.create_or_get_file(user_id, html_content)

            # Create the HTML embed tag
            html_embed_tag = f"{{{{HTML_FILE_ID_{file_id}}}}}"

            # Append the HTML embed tag to the original content
            body["messages"][-1]["content"] = f"{original_content}\n\n{html_embed_tag}"

            # Determine if data was found
            has_data = "No Data Detected" not in html_content

            await __event_emitter__({
                "type": "status",
                "data": {
                    "description": f"✅ Visualization ready! (Generated by: {generation_method.upper()})" if has_data else "ℹ️ No data to visualize",
                    "done": True,
                },
            })

            if has_data:
                await __event_emitter__({
                    "type": "notification",
                    "data": {
                        "type": "info",
                        "content": f"Created visualization using {generation_method.upper()} method!"
                    }
                })

            logger.debug(f"Visualization action completed successfully (method: {generation_method})")

        except Exception as e:
            error_message = f"Error creating visualization: {str(e)}"
            logger.error(error_message)

            await __event_emitter__({
                "type": "status",
                "data": {
                    "description": "❌ Error creating visualization",
                    "done": True,
                },
            })

            await __event_emitter__({
                "type": "notification",
                "data": {
                    "type": "error",
                    "content": error_message
                }
            })

        return body
