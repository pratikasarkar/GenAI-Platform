# Create: src/core/prompts/template_library.py
"""
Professional prompt template library for IntelliResearch Platform
"""
from typing import Dict, Any, Optional, List
from string import Template
from enum import Enum
import json

class PromptCategory(Enum):
    ANALYSIS = "analysis"
    EXTRACTION = "extraction"
    GENERATION = "generation"
    REASONING = "reasoning"
    CLASSIFICATION = "classification"
    SUMMARIZATION = "summarization"

class PromptTemplate:
    """A reusable prompt template"""
    
    def __init__(
        self,
        name: str,
        category: PromptCategory,
        template: str,
        variables: List[str],
        description: str,
        examples: Optional[List[Dict]] = None,
        system_message: Optional[str] = None
    ):
        self.name = name
        self.category = category
        self.template = Template(template)
        self.variables = variables
        self.description = description
        self.examples = examples or []
        self.system_message = system_message
    
    def format(self, **kwargs) -> str:
        """Format the template with provided variables"""
        # Check all required variables are provided
        missing = set(self.variables) - set(kwargs.keys())
        if missing:
            raise ValueError(f"Missing required variables: {missing}")
        
        return self.template.safe_substitute(**kwargs)
    
    def to_messages(self, **kwargs) -> List[Dict[str, str]]:
        """Convert to message format for API calls"""
        messages = []
        
        if self.system_message:
            messages.append({"role": "system", "content": self.system_message})
        
        # Add examples if few-shot
        for example in self.examples:
            messages.append({"role": "user", "content": example["input"]})
            messages.append({"role": "assistant", "content": example["output"]})
        
        # Add actual prompt
        messages.append({"role": "user", "content": self.format(**kwargs)})
        
        return messages

class PromptLibrary:
    """Central library of all prompt templates"""
    
    def __init__(self):
        self.templates: Dict[str, PromptTemplate] = {}
        self._initialize_templates()
    
    def _initialize_templates(self):
        """Initialize with IntelliResearch Platform templates"""
        
        # Document Analysis Template
        self.add_template(
            PromptTemplate(
                name="document_analysis",
                category=PromptCategory.ANALYSIS,
                template="""Analyze the following document and provide a comprehensive analysis:

Document: $document

Please provide:
1. Document Type: [Identify the type of document]
2. Main Topic: [Primary subject matter]
3. Key Points: [List 3-5 most important points]
4. Sentiment: [Overall tone/sentiment if applicable]
5. Entities: [Important people, organizations, locations mentioned]
6. Actionable Insights: [What actions could be taken based on this]
7. Quality Assessment: [Rate document quality and credibility]
8. Related Topics: [Suggest related areas for further research]

Format your response as a structured analysis.""",
                variables=["document"],
                description="Comprehensive document analysis for research platform"
            )
        )
        
        # Research Query Expansion
        self.add_template(
            PromptTemplate(
                name="query_expansion",
                category=PromptCategory.GENERATION,
                template="""Expand the following research query to improve search results:

Original Query: $query
Domain: $domain

Generate:
1. Synonyms and related terms
2. Broader concepts (hypernyms)
3. Narrower concepts (hyponyms)
4. Related technical terms
5. Common abbreviations/acronyms
6. Alternative phrasings

Output as JSON:
{
    "synonyms": [],
    "broader": [],
    "narrower": [],
    "technical": [],
    "abbreviations": [],
    "alternatives": []
}""",
                variables=["query", "domain"],
                description="Expand search queries for better retrieval"
            )
        )
        
        # Information Extraction
        self.add_template(
            PromptTemplate(
                name="entity_extraction",
                category=PromptCategory.EXTRACTION,
                template="""Extract all named entities from the following text:

Text: $text

Extract and categorize:
- People (PER): Full names and titles
- Organizations (ORG): Companies, institutions, agencies
- Locations (LOC): Cities, countries, addresses
- Dates (DATE): Specific dates, time periods
- Money (MONEY): Financial amounts, currencies
- Percentages (PERCENT): Any percentage values
- Products (PROD): Product or service names
- Events (EVENT): Named events, conferences

Output format:
{
    "PER": [],
    "ORG": [],
    "LOC": [],
    "DATE": [],
    "MONEY": [],
    "PERCENT": [],
    "PROD": [],
    "EVENT": []
}""",
                variables=["text"],
                description="Extract named entities for knowledge graph"
            )
        )
        
        # Report Generation
        self.add_template(
            PromptTemplate(
                name="research_report",
                category=PromptCategory.GENERATION,
                template="""Generate a professional research report based on the following information:

Topic: $topic
Key Findings: $findings
Data Sources: $sources
Target Audience: $audience

Structure the report with:
1. Executive Summary (2-3 sentences)
2. Introduction (Context and objectives)
3. Methodology (How information was gathered)
4. Key Findings (Main discoveries with evidence)
5. Analysis (What the findings mean)
6. Recommendations (Actionable next steps)
7. Conclusion (Summary and future outlook)
8. References (Cited sources)

Tone: Professional, objective, and $tone
Length: Approximately $length words""",
                variables=["topic", "findings", "sources", "audience", "tone", "length"],
                description="Generate structured research reports"
            )
        )
        
        # Fact Checking
        self.add_template(
            PromptTemplate(
                name="fact_check",
                category=PromptCategory.REASONING,
                template="""Fact-check the following claim:

Claim: $claim
Context: $context
Source: $source

Analyze:
1. Claim Assessment: [Break down what is being claimed]
2. Verifiable Facts: [Identify checkable facts]
3. Logic Check: [Assess logical consistency]
4. Source Credibility: [Evaluate the source reliability]
5. Supporting Evidence: [What supports this claim]
6. Contradicting Evidence: [What contradicts this claim]
7. Verdict: [TRUE/FALSE/PARTIALLY TRUE/UNVERIFIABLE]
8. Confidence: [0-100% confidence in verdict]
9. Explanation: [Detailed reasoning for verdict]

Provide a thorough fact-check analysis.""",
                variables=["claim", "context", "source"],
                description="Fact-check claims for research validation"
            )
        )
        
        # Multi-Document Summarization
        self.add_template(
            PromptTemplate(
                name="multi_doc_summary",
                category=PromptCategory.SUMMARIZATION,
                template="""Synthesize information from multiple documents:

Documents:
$documents

Task: Create a unified summary that:
1. Identifies common themes across documents
2. Highlights unique information from each source
3. Resolves any contradictions
4. Maintains source attribution
5. Provides a coherent narrative

Summary Type: $summary_type
Target Length: $target_length words
Focus Areas: $focus_areas

Generate the summary with clear source citations [Doc1], [Doc2], etc.""",
                variables=["documents", "summary_type", "target_length", "focus_areas"],
                description="Synthesize multiple documents into coherent summary",
                system_message="You are an expert research analyst skilled at synthesizing information from multiple sources."
            )
        )
    
    def add_template(self, template: PromptTemplate):
        """Add a template to the library"""
        self.templates[template.name] = template
    
    def get_template(self, name: str) -> PromptTemplate:
        """Get a template by name"""
        if name not in self.templates:
            raise KeyError(f"Template '{name}' not found")
        return self.templates[name]
    
    def list_templates(self, category: Optional[PromptCategory] = None) -> List[str]:
        """List available templates"""
        if category:
            return [name for name, tmpl in self.templates.items() 
                   if tmpl.category == category]
        return list(self.templates.keys())
    
    def export_templates(self, filepath: str):
        """Export templates to JSON file"""
        export_data = {}
        for name, template in self.templates.items():
            export_data[name] = {
                "category": template.category.value,
                "description": template.description,
                "variables": template.variables,
                "template": template.template.template,
                "system_message": template.system_message,
                "examples": template.examples
            }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
    
    def import_templates(self, filepath: str):
        """Import templates from JSON file"""
        with open(filepath, 'r') as f:
            import_data = json.load(f)
        
        for name, data in import_data.items():
            template = PromptTemplate(
                name=name,
                category=PromptCategory(data["category"]),
                template=data["template"],
                variables=data["variables"],
                description=data["description"],
                examples=data.get("examples", []),
                system_message=data.get("system_message")
            )
            self.add_template(template)

# Usage example
if __name__ == "__main__":
    library = PromptLibrary()
    
    # Use document analysis template
    doc_template = library.get_template("document_analysis")
    prompt = doc_template.format(
        document="This is a sample research paper about climate change..."
    )
    print("Document Analysis Prompt:")
    print(prompt)
    
    # Use query expansion template
    query_template = library.get_template("query_expansion")
    prompt = query_template.format(
        query="machine learning applications",
        domain="healthcare"
    )
    print("\nQuery Expansion Prompt:")
    print(prompt)
    
    # List all available templates
    print("\nAvailable Templates:")
    for category in PromptCategory:
        templates = library.list_templates(category)
        if templates:
            print(f"\n{category.value.title()}:")
            for tmpl in templates:
                print(f"  - {tmpl}")