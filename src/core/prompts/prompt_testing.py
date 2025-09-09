# Create: src/core/prompts/prompt_testing.py
"""
Comprehensive prompt testing and validation framework
"""
from dataclasses import dataclass
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from typing import Dict, Any
from openai import OpenAI
import os
from dotenv import load_dotenv
from template_library import PromptLibrary, PromptTemplate

load_dotenv()

@dataclass
class TestCase:
    """A single test case for prompt validation"""
    name: str
    input_data: Dict[str, Any]
    expected_output: Any
    validation_type: str  # "exact", "contains", "regex", "custom"
    custom_validator: Optional[Callable] = None

@dataclass
class TestResult:
    """Result of a single test"""
    test_name: str
    passed: bool
    actual_output: str
    expected_output: Any
    execution_time: float
    error: Optional[str] = None

class PromptTestSuite:
    """Comprehensive testing suite for prompts"""
    
    def __init__(self, model: str = "gpt-3.5-turbo"):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = model
        self.test_results: List[TestResult] = []
    
    def run_test_suite(
        self,
        prompt_template: PromptTemplate,
        test_cases: List[TestCase]
    ) -> Dict[str, Any]:
        """Run a complete test suite on a prompt template"""
        
        print(f"🧪 Running test suite for: {prompt_template.name}")
        print(f"Total test cases: {len(test_cases)}")
        print("="*60)
        
        results = []
        total_time = 0
        
        for test_case in test_cases:
            result = self._run_single_test(prompt_template, test_case)
            results.append(result)
            total_time += result.execution_time
            
            # Print progress
            status = "✅" if result.passed else "❌"
            print(f"{status} {test_case.name}: {result.passed}")
        
        # Calculate metrics
        passed = sum(1 for r in results if r.passed)
        failed = len(results) - passed
        pass_rate = (passed / len(results)) * 100 if results else 0
        
        summary = {
            "template_name": prompt_template.name,
            "total_tests": len(test_cases),
            "passed": passed,
            "failed": failed,
            "pass_rate": pass_rate,
            "total_execution_time": total_time,
            "average_execution_time": total_time / len(results) if results else 0,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
        self._generate_report(summary)
        
        return summary
    
    def _run_single_test(
        self,
        prompt_template: PromptTemplate,
        test_case: TestCase
    ) -> TestResult:
        """Run a single test case"""
        
        start_time = time.time()
        
        try:
            
            # Format prompt with test input
            prompt = prompt_template.format(**test_case.input_data)
            
            validator = PromptValidator()
            validation = validator.validate_prompt_structure(prompt)
            print(f"Valid: {validation['valid']}")
            if validation['warnings']:
                print("Warnings:", validation['warnings'])
            
            # Get response from LLM
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3  # Low temperature for consistent testing
            )
            
            actual_output = response.choices[0].message.content
            if actual_output is None:
                actual_output = ""
            execution_time = time.time() - start_time
            
            # Validate output
            passed = self._validate_output(
                actual_output,
                test_case.expected_output,
                test_case.validation_type,
                test_case.custom_validator
            )
            
            return TestResult(
                test_name=test_case.name,
                passed=passed,
                actual_output=actual_output,
                expected_output=test_case.expected_output,
                execution_time=execution_time
            )
            
        except Exception as e:
            return TestResult(
                test_name=test_case.name,
                passed=False,
                actual_output="",
                expected_output=test_case.expected_output,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def _validate_output(
        self,
        actual: str,
        expected: Any,
        validation_type: str,
        custom_validator: Optional[Callable]
    ) -> bool:
        """Validate output based on validation type"""
        
        if validation_type == "exact":
            return actual.strip() == str(expected).strip()
        
        elif validation_type == "contains":
            if isinstance(expected, list):
                return all(str(item) in actual for item in expected)
            return str(expected) in actual
        
        elif validation_type == "regex":
            import re
            return bool(re.search(expected, actual))
        
        elif validation_type == "custom" and custom_validator:
            return custom_validator(actual, expected)
        
        return False
    
    def _generate_report(self, summary: Dict[str, Any]):
        """Generate a test report"""
        
        print("\n" + "="*60)
        print("📊 TEST SUMMARY")
        print("="*60)
        print(f"Template: {summary['template_name']}")
        print(f"Pass Rate: {summary['pass_rate']:.1f}%")
        print(f"Passed: {summary['passed']}/{summary['total_tests']}")
        print(f"Failed: {summary['failed']}/{summary['total_tests']}")
        print(f"Avg Execution Time: {summary['average_execution_time']:.2f}s")
        
        if summary['failed'] > 0:
            print("\n❌ Failed Tests:")
            for result in summary['results']:
                if not result.passed:
                    print(f"  - {result.test_name}")
                    if result.error:
                        print(f"    Error: {result.error}")
        
        # Save to file
        report_file = f"test_report_{summary['template_name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            # Convert dataclass objects to dicts for JSON serialization
            json_summary = {
                **summary,
                "results": [
                    {
                        "test_name": r.test_name,
                        "passed": r.passed,
                        "actual_output": r.actual_output[:200],  # Truncate for readability
                        "expected_output": str(r.expected_output),
                        "execution_time": r.execution_time,
                        "error": r.error
                    }
                    for r in summary["results"]
                ]
            }
            json.dump(json_summary, f, indent=2)
        
        print(f"\n💾 Report saved to: {report_file}")

class PromptValidator:
    """Validate prompts for common issues"""
    
    @staticmethod
    def validate_prompt_structure(prompt: str) -> Dict[str, Any]:
        """Check for common prompt structure issues"""
        
        issues = []
        warnings = []
        
        print()
        print(prompt)
        print()
        
        # Check length
        if len(prompt) < 10:
            issues.append("Prompt is too short (< 10 characters)")
        elif len(prompt) > 4000:
            warnings.append("Prompt is very long (> 4000 characters)")
        
        # Check for clear instructions
        instruction_words = ["explain", "describe", "list", "analyze", "create", "generate", "summarize", "compare", "contrast", "define", "outline", "provide", "write", "extract"]
        if not any(word in prompt.lower() for word in instruction_words):
            warnings.append("No clear action word found")
        
        # Check for ambiguity
        ambiguous_phrases = ["somehow", "maybe", "sort of", "kind of", "whatever"]
        for phrase in ambiguous_phrases:
            if phrase in prompt.lower():
                warnings.append(f"Ambiguous phrase detected: '{phrase}'")
        
        # Check for structure markers
        if not any(marker in prompt for marker in [":", "\n", "•", "-", "1."]):
            warnings.append("No structure markers found (consider adding formatting)")
        
        # Check for variables (template placeholders)
        import re
        variables = re.findall(r'\$\w+', prompt)
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings,
            "variables_found": variables,
            "word_count": len(prompt.split()),
            "character_count": len(prompt)
        }
    
    @staticmethod
    def validate_json_output(prompt: str) -> bool:
        """Check if prompt properly requests JSON output"""
        
        json_indicators = [
            "json", "JSON",
            "format:", "Format:",
            "{", "}",
            "structure:", "Structure:"
        ]
        
        return any(indicator in prompt for indicator in json_indicators)

# Usage example for IntelliResearch Platform
if __name__ == "__main__":
    # Initialize test suite
    test_suite = PromptTestSuite()
    
    # Get a template from our library
    library = PromptLibrary()
    entity_template = library.get_template("entity_extraction")
    
    # Define test cases
    test_cases = [
        TestCase(
            name="Simple entity extraction",
            input_data={
                "text": "John Smith from Microsoft will meet Sarah Chen from Google tomorrow."
            },
            expected_output=["John Smith", "Microsoft", "Sarah Chen", "Google"],
            validation_type="contains"
        ),
        TestCase(
            name="Date extraction",
            input_data={
                "text": "The conference is scheduled for January 15, 2024 in San Francisco."
            },
            expected_output=["January 15, 2024", "San Francisco"],
            validation_type="contains"
        ),
        TestCase(
            name="Money extraction",
            input_data={
                "text": "The project budget is $2.5 million with a 10% contingency."
            },
            expected_output=["$2.5 million", "10%"],
            validation_type="contains"
        )
    ]
    
    # Run test suite
    results = test_suite.run_test_suite(entity_template, test_cases)
    
    # Validate prompt structure
    # validator = PromptValidator()
    # validation = validator.validate_prompt_structure(entity_template.template.template)
    
    # print("\n📋 Prompt Structure Validation:")
    # print(f"Valid: {validation['valid']}")
    # if validation['warnings']:
    #     print("Warnings:", validation['warnings'])