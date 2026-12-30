import re
import sys
from typing import Dict, Any, List, Optional
from tools import AVAILABLE_TOOLS, get_tool
from reflection import ReflectionEngine, ReflectionResult


class ReActAgent:
   
    def __init__(self, max_iterations: int = 3, verbose: bool = True):
        self.max_iterations = max_iterations
        self.verbose = verbose
        self.reflection_engine = ReflectionEngine()
        self.tools = AVAILABLE_TOOLS

    def _extract_math_expression(self, query: str) -> Optional[str]:
        """Extracts clean arithmetic expression from natural language query."""
        # Find numeric expression with operators, e.g. "25 * 4", "25 x 4", "100 + 50", "(10 + 2) * 5"
        clean = query.strip()
        # Match sequences of numbers and arithmetic operators
        match = re.search(r'(\(?-?\d+(?:\.\d+)?(?:\s*[\+\-\*\/\×\÷\^xX]\s*\(?-?\d+(?:\.\d+)?\)?)+)', clean)
        if match:
            return match.group(1).strip()
        return None

    def _extract_country_name(self, query: str) -> Optional[str]:
        """Extracts country name from query like 'Tell me information about Pakistan.'"""
        clean = re.sub(r'[\?\.\!\,]', '', query).strip()
        patterns = [
            r'(?:information\s+about|info\s+about|details\s+about|tell\s+me\s+about)\s+([a-zA-Z\s]+)',
            r'(?:capital\s+of|population\s+of|weather\s+in)\s+([a-zA-Z\s]+)',
            r'(?:country)\s+([a-zA-Z\s]+)',
            r'(?:about)\s+([a-zA-Z\s]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, clean, re.IGNORECASE)
            if match:
                country = match.group(1).strip()
                # Remove filler words like "the", "a"
                country = re.sub(r'^(the|a)\s+', '', country, flags=re.IGNORECASE).strip()
                return country
        
        # Check against known words if no prefix matched
        words = [w for w in clean.split() if w.lower() not in ["tell", "me", "what", "is", "the", "info", "information", "about", "give", "country"]]
        return " ".join(words) if words else clean

    def reason(self, query: str, context: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Reasoning Step (Thought):
        Examines user query and conversation context to select an action.
        """
        query_lower = query.lower()
        
        if context:
            last_step = context[-1]
            last_reflection = last_step.get("reflection")
            if last_reflection and last_reflection.get("status") == "RETRY_SUGGESTED":
                return {
                    "thought": f"Previous attempt failed. Reflection advised retry with tool '{last_reflection['suggested_tool']}' and parameter '{last_reflection['suggested_input']}'.",
                    "action": last_reflection["suggested_tool"],
                    "action_input": last_reflection["suggested_input"]
                }

        math_expr = self._extract_math_expression(query)
        if math_expr or any(k in query_lower for k in ["calculate", "multiply", "divide", "add", "subtract", "+", "-", "*", "/", "×"]):
            expr = math_expr if math_expr else query
            if math_expr:
                # Normalize symbols so CalculatorTool accepts queries like "25 × 4", "25 x 4", or "10 ÷ 2"
                expr = expr.replace("×", "*").replace("÷", "/").replace("^", "**")
                expr = expr.replace("x", "*").replace("X", "*")
            return {
                "thought": "Mathematical question hai. Calculator tool execute hoga.",
                "action": "calculator",
                "action_input": expr
            }

        if any(k in query_lower for k in ["country", "pakistan", "capital", "population", "information about", "info about", "about "]):
            country = self._extract_country_name(query)
            return {
                "thought": "Country information chahiye. REST Countries API call karni hai.",
                "action": "country_api",
                "action_input": country or query
            }

        return {
            "thought": "General query detected. Attempting information retrieval via knowledge tool.",
            "action": "country_api",
            "action_input": query
        }

    def format_final_answer(self, query: str, tool_name: str, observation: Dict[str, Any]) -> str:
        """Formats the final answer based on the verified observation."""
        if tool_name == "calculator":
            res = observation.get("result")
            return f"{res}"

        elif tool_name == "country_api":
            data = observation.get("data")
            if data:
                country_name = data.get("country") or data.get("name") or "Unknown"
                population = data.get("population", "Unknown")
                if isinstance(population, (int, float)):
                    population = f"{population:,}"
                area = data.get("area_km2", data.get("area_sq_km", "Unknown"))
                if isinstance(area, (int, float)):
                    area = f"{area:,} sq km"
                elif area != "Unknown":
                    area = f"{area} sq km"
                currencies = data.get("currencies", "Unknown")
                if isinstance(currencies, list):
                    currencies = ", ".join(currencies) if currencies else "Unknown"
                languages = data.get("languages", "Unknown")
                if isinstance(languages, list):
                    languages = ", ".join(languages) if languages else "Unknown"

                lines = [
                    f"Information about {country_name}:",
                    f"  - Capital: {data.get('capital', 'Unknown')}",
                    f"  - Region: {data.get('region', 'Unknown')}",
                    f"  - Population: {population}",
                    f"  - Area: {area}",
                    f"  - Currencies: {currencies}",
                    f"  - Languages: {languages}",
                ]
                return "\n".join(lines)
            return f"Could not retrieve structured country information: {observation.get('error')}"

        return str(observation)

    def run(self, query: str, simulate_initial_error: bool = False) -> Dict[str, Any]:
        """
        Executes the ReAct Control Loop:
        Reason -> Act -> Observe -> Reflect -> [Retry if needed] -> Final Answer
        """
        trajectory: List[Dict[str, Any]] = []
        iteration = 0

        if self.verbose:
            print("\n" + "=" * 60)
            print(f"USER INPUT: {query}")
            print("=" * 60)

        while iteration < self.max_iterations:
            iteration += 1

            reasoning = self.reason(query, trajectory)
            thought = reasoning["thought"]
            action = reasoning["action"]
            action_input = reasoning["action_input"]

            if self.verbose:
                print(f"\n[Iteration {iteration}]")
                print(f"- Reason: {thought}")
                print(f"- Act: Calling tool '{action}' with input '{action_input}'")

            tool = get_tool(action)
            if not tool:
                observation = {"success": False, "error": f"Tool '{action}' not found in registry."}
            else:
                # Support simulating initial error for testing reflection recovery (Example 3)
                if simulate_initial_error and iteration == 1 and action == "country_api":
                    observation = {
                        "success": False,
                        "data": None,
                        "error": "Simulated connection timeout (demo error recovery)."
                    }
                else:
                    observation = tool.execute(action_input)

            if self.verbose:
                if observation.get("success"):
                    data_obj = observation.get("data") or {}
                    obs_summary = observation.get("result") if "result" in observation else data_obj.get("country") or data_obj.get("name", "Data received")
                    print(f"- Observe: Result received: {obs_summary}")
                else:
                    print(f"- Observe: Error received: {observation.get('error')}")

            reflection: ReflectionResult = self.reflection_engine.reflect(
                tool_name=action,
                query=query,
                tool_input=action_input,
                observation=observation
            )

            if self.verbose:
                print(f"- Reflect: {reflection.critique}")

            # Record step in trajectory
            step_record = {
                "iteration": iteration,
                "thought": thought,
                "action": action,
                "action_input": action_input,
                "observation": observation,
                "reflection": reflection.to_dict()
            }
            trajectory.append(step_record)

            if reflection.is_valid:
                final_answer = self.format_final_answer(query, action, observation)
                if self.verbose:
                    print("-" * 60)
                    print(f"Final Answer: {final_answer}")
                    print("-" * 60)
                return {
                    "success": True,
                    "query": query,
                    "final_answer": final_answer,
                    "iterations": iteration,
                    "trajectory": trajectory
                }
            
            if reflection.status == "RETRY_SUGGESTED":
                if self.verbose:
                    print(f"-> Recovery Action: Error analyze karke retry karega: '{reflection.suggested_tool}' ('{reflection.suggested_input}')")
                # Continue loop to next iteration
                continue
            else:
                # Fatal or unrecoverable error
                final_answer = f"Error: Unable to complete request. {reflection.critique}"
                if self.verbose:
                    print("-" * 60)
                    print(f"Final Answer: {final_answer}")
                    print("-" * 60)
                return {
                    "success": False,
                    "query": query,
                    "final_answer": final_answer,
                    "iterations": iteration,
                    "trajectory": trajectory
                }

        exhausted_answer = f"Error: Max iterations ({self.max_iterations}) reached without finding a valid answer."
        if self.verbose:
            print(f"Final Answer: {exhausted_answer}")
        return {
            "success": False,
            "query": query,
            "final_answer": exhausted_answer,
            "iterations": iteration,
            "trajectory": trajectory
        }
