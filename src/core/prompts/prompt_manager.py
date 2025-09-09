# Create: src/core/prompts/prompt_manager.py
"""
Central prompt management system for IntelliResearch Platform
"""
from typing import Dict, Any
import json
from datetime import datetime
import hashlib
from template_library import PromptLibrary, PromptTemplate
from string import Template

class PromptManager:
    """Manage all prompts for the IntelliResearch Platform"""
    
    def __init__(self):
        self.library = PromptLibrary()
        self.cache = {}
        self.usage_stats = {}
        self.version_history = {}
    
    def get_prompt_for_task(
        self,
        task_type: str,
        context: Dict[str, Any],
        use_cache: bool = True
    ) -> str:
        """Get the best prompt for a specific task"""
        
        # Generate cache key
        cache_key = self._generate_cache_key(task_type, context)
        
        # Check cache
        if use_cache and cache_key in self.cache:
            self._track_usage(task_type, "cache_hit")
            return self.cache[cache_key]
        
        # Select appropriate template
        template = self._select_template(task_type, context)
        
        # Generate prompt
        prompt = template.format(**context)
        
        # Cache result
        self.cache[cache_key] = prompt
        
        # Track usage
        self._track_usage(task_type, "generated")
        
        return prompt
    
    def _select_template(
        self,
        task_type: str,
        context: Dict[str, Any]
    ) -> PromptTemplate:
        """Select the best template based on task and context"""
        
        # Map task types to template names
        task_mapping = {
            "analyze_document": "document_analysis",
            "extract_entities": "entity_extraction",
            "expand_query": "query_expansion",
            "generate_report": "research_report",
            "fact_check": "fact_check",
            "summarize": "multi_doc_summary"
        }
        
        template_name = task_mapping.get(task_type)
        
        if not template_name:
            raise ValueError(f"Unknown task type: {task_type}")
        
        return self.library.get_template(template_name)
    
    def _generate_cache_key(
        self,
        task_type: str,
        context: Dict[str, Any]
    ) -> str:
        """Generate a cache key for prompt reuse"""
        
        # Create stable string representation
        context_str = json.dumps(context, sort_keys=True)
        combined = f"{task_type}:{context_str}"
        
        # Hash for compact key
        return hashlib.md5(combined.encode()).hexdigest()
    
    def _track_usage(self, task_type: str, status: str):
        """Track prompt usage statistics"""
        
        if task_type not in self.usage_stats:
            self.usage_stats[task_type] = {
                "generated": 0,
                "cache_hit": 0,
                "total": 0
            }
        
        self.usage_stats[task_type][status] += 1
        self.usage_stats[task_type]["total"] += 1
    
    def get_usage_report(self) -> Dict[str, Any]:
        """Get usage statistics report"""
        
        total_prompts = sum(stats["total"] for stats in self.usage_stats.values())
        total_cache_hits = sum(stats.get("cache_hit", 0) for stats in self.usage_stats.values())
        
        cache_hit_rate = (total_cache_hits / total_prompts * 100) if total_prompts > 0 else 0
        
        return {
            "total_prompts_served": total_prompts,
            "cache_hit_rate": f"{cache_hit_rate:.1f}%",
            "by_task_type": self.usage_stats,
            "cache_size": len(self.cache),
            "templates_available": len(self.library.templates)
        }
    
    def version_prompt(
        self,
        template_name: str,
        new_template: str,
        changelog: str
    ):
        """Version control for prompt templates"""
        
        if template_name not in self.version_history:
            self.version_history[template_name] = []
        
        # Store old version
        old_template = self.library.get_template(template_name)
        
        self.version_history[template_name].append({
            "version": len(self.version_history[template_name]) + 1,
            "template": old_template.template.template,
            "timestamp": datetime.now().isoformat(),
            "changelog": changelog
        })
        
        # Update template
        old_template.template = Template(new_template)
        
        # Clear cache for this template
        self._clear_cache_for_template(template_name)
    
    def _clear_cache_for_template(self, template_name: str):
        """Clear cache entries for a specific template"""
        
        # Clear relevant cache entries
        keys_to_remove = []
        for key in self.cache:
            # You'd need to track which keys belong to which template
            # This is a simplified version
            pass
        
        for key in keys_to_remove:
            del self.cache[key]

# Integration example
if __name__ == "__main__":
    # Initialize prompt manager for IntelliResearch
    manager = PromptManager()
    
    # Example: Document analysis task
    document_context = {
        "document": "Quarterly earnings report showing 15% revenue growth..."
    }
    
    prompt = manager.get_prompt_for_task(
        task_type="analyze_document",
        context=document_context
    )
    
    print("Generated Prompt:")
    print(prompt[:500] + "...")
    
    # Example: Entity extraction
    entity_context = {
        "text": "Apple Inc. announced that Tim Cook will visit China next month."
    }
    
    prompt = manager.get_prompt_for_task(
        task_type="extract_entities",
        context=entity_context
    )
    
    print("\nEntity Extraction Prompt:")
    print(prompt[:500] + "...")
    
    # Get usage report
    print("\n📊 Usage Report:")
    report = manager.get_usage_report()
    print(json.dumps(report, indent=2))