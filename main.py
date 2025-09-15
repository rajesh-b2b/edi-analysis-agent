#!/usr/bin/env python3
"""
EDI Analysis Agent - Autonomous Analysis Engine
Intelligent agent that learns and adapts EDI error correction strategies

Usage: python main.py
"""

import json
import csv
import time
import random
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional, List, Dict, Any, Tuple
from enum import Enum


class AgentState(Enum):
    INITIALIZING = "initializing"
    ANALYZING = "analyzing"
    LEARNING = "learning"
    DECIDING = "deciding"
    IDLE = "idle"


@dataclass
class HistoricalResult:
    """Track historical correction outcomes for learning"""
    correction_type: str
    confidence_used: float
    success: bool
    processing_time: float
    feedback_score: float
    timestamp: str


@dataclass
class LearningMetrics:
    """Agent's learning and performance metrics"""
    total_processed: int = 0
    success_rate: float = 0.0
    avg_confidence: float = 0.0
    processing_speed: float = 0.0
    improvement_rate: float = 0.0
    last_learning_update: str = ""


@dataclass
class AnalysisResult:
    """Result of agent's analysis with decision reasoning"""
    invoice_id: str
    original_invoice_id: str
    vendor: str
    amount: float
    status: str
    corrections: List[Dict[str, Any]]
    correction_summary: str
    agent_reasoning: str
    confidence_score: float
    decision_factors: List[str]
    alternative_solutions: List[str]
    timestamp: str
    processing_time: float


class IntelligenceEngine:
    """Core intelligence for decision-making and learning"""
    
    def __init__(self):
        self.knowledge_base = self.load_knowledge_base()
        self.learning_metrics = LearningMetrics()
        self.historical_results = []
        
    def load_knowledge_base(self) -> Dict[str, Any]:
        """Load or initialize knowledge base"""
        kb_file = Path("agent_knowledge.json")
        
        if kb_file.exists():
            with open(kb_file, 'r') as f:
                return json.load(f)
        
        # Initialize with base knowledge
        return {
            "correction_patterns": {
                "missing_big02": {
                    "success_rate": 0.85,
                    "preferred_strategies": ["ref_ia_extraction", "vendor_date_pattern"],
                    "confidence_thresholds": {"high": 0.9, "medium": 0.7, "low": 0.5}
                }
            },
            "vendor_preferences": {},
            "strategy_effectiveness": {},
            "learned_patterns": []
        }
    
    def save_knowledge_base(self):
        """Persist learned knowledge"""
        with open("agent_knowledge.json", 'w') as f:
            json.dump(self.knowledge_base, f, indent=2)
    
    def analyze_correction_strategy(self, error_type: str, vendor: str, edi_content: str) -> Dict[str, Any]:
        """Intelligent analysis of best correction strategy"""
        
        strategies = []
        
        # Strategy 1: REF*IA extraction
        ref_number = self.extract_reference_number(edi_content)
        if ref_number:
            strategies.append({
                "method": "ref_ia_extraction",
                "confidence": 0.90,
                "reasoning": f"Found REF*IA reference: {ref_number}",
                "result": f"{ref_number}-AI"
            })
        
        # Strategy 2: Vendor pattern analysis
        vendor_pattern = self.analyze_vendor_pattern(vendor)
        strategies.append({
            "method": "vendor_pattern",
            "confidence": vendor_pattern["confidence"],
            "reasoning": vendor_pattern["reasoning"],
            "result": vendor_pattern["result"]
        })
        
        # Strategy 3: Historical learning
        if vendor in self.knowledge_base.get("vendor_preferences", {}):
            historical = self.knowledge_base["vendor_preferences"][vendor]
            strategies.append({
                "method": "historical_learning",
                "confidence": historical.get("success_rate", 0.6),
                "reasoning": f"Based on {historical['sample_size']} previous corrections",
                "result": self.apply_learned_pattern(vendor, error_type)
            })
        
        # Select best strategy
        best_strategy = max(strategies, key=lambda x: x["confidence"])
        
        return {
            "selected_strategy": best_strategy,
            "all_strategies": strategies,
            "decision_reasoning": f"Selected {best_strategy['method']} with {best_strategy['confidence']:.0%} confidence"
        }
    
    def extract_reference_number(self, edi_content: str) -> Optional[str]:
        """Extract reference number from EDI content"""
        segments = edi_content.replace('\n', '').split('~')
        
        for segment in segments:
            if segment.startswith('REF*IA*'):
                parts = segment.split('*')
                if len(parts) > 2:
                    return parts[2]
        return None
    
    def analyze_vendor_pattern(self, vendor: str) -> Dict[str, Any]:
        """Analyze vendor naming patterns"""
        vendor_clean = vendor.replace(' ', '').replace('.', '').replace(',', '').upper()
        
        # Intelligent abbreviation logic
        if len(vendor_clean) <= 8:
            abbreviation = vendor_clean
            confidence = 0.8
        else:
            # Take first letters of each word or first 8 chars
            words = vendor.upper().split()
            if len(words) > 1:
                abbreviation = ''.join(word[0] for word in words)[:8]
                confidence = 0.75
            else:
                abbreviation = vendor_clean[:8]
                confidence = 0.7
        
        date_str = datetime.now().strftime('%m%d')
        result = f"{abbreviation}-{date_str}-AI"
        
        return {
            "result": result,
            "confidence": confidence,
            "reasoning": f"Generated from vendor abbreviation: {abbreviation}"
        }
    
    def apply_learned_pattern(self, vendor: str, error_type: str) -> str:
        """Apply previously learned patterns"""
        # Simplified learning application
        base = vendor.replace(' ', '')[:6].upper()
        sequence = len(self.historical_results) % 1000
        return f"{base}-{sequence:03d}-AI"
    
    def learn_from_result(self, result: HistoricalResult):
        """Update knowledge base from correction outcome"""
        
        self.historical_results.append(result)
        
        # Update metrics
        self.learning_metrics.total_processed += 1
        
        # Calculate new success rate
        recent_results = self.historical_results[-20:]  # Last 20 results
        success_count = sum(1 for r in recent_results if r.success)
        self.learning_metrics.success_rate = success_count / len(recent_results)
        
        # Update vendor preferences
        if result.correction_type == "missing_big02":
            pattern_key = "missing_big02"
            if pattern_key not in self.knowledge_base["correction_patterns"]:
                self.knowledge_base["correction_patterns"][pattern_key] = {
                    "success_rate": 0.0,
                    "sample_size": 0
                }
            
            pattern = self.knowledge_base["correction_patterns"][pattern_key]
            old_rate = pattern.get("success_rate", 0.0)
            old_size = pattern.get("sample_size", 0)
            
            new_size = old_size + 1
            new_rate = (old_rate * old_size + (1.0 if result.success else 0.0)) / new_size
            
            pattern["success_rate"] = new_rate
            pattern["sample_size"] = new_size
        
        self.learning_metrics.last_learning_update = datetime.now().isoformat()
        
        # Save updated knowledge
        self.save_knowledge_base()


class EDIAnalysisAgent:
    """Autonomous EDI Analysis Agent with Intelligence"""
    
    def __init__(self, errors_csv: str, edi_folder: str):
        self.errors_csv = errors_csv
        self.edi_folder = Path(edi_folder)
        self.state = AgentState.INITIALIZING
        self.intelligence = IntelligenceEngine()
        self.session_start = datetime.now()
        
    def log_state_change(self, new_state: AgentState, context: str = ""):
        """Log agent state transitions"""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        print(f"[{timestamp}] Agent State: {new_state.value.upper()}")
        if context:
            print(f"             Context: {context}")
        self.state = new_state
    
    def autonomous_error_discovery(self) -> List[Dict[str, Any]]:
        """Autonomously discover and prioritize errors"""
        
        self.log_state_change(AgentState.ANALYZING, "Discovering pending errors")
        
        errors = []
        with open(self.errors_csv, 'r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row.get('status', 'pending') == 'pending':
                    # Agent assigns priority based on multiple factors
                    priority_score = self.calculate_priority_score(row)
                    
                    errors.append({
                        'data': row,
                        'priority_score': priority_score,
                        'discovery_time': datetime.now().isoformat()
                    })
        
        # Sort by priority (agent decision-making)
        errors.sort(key=lambda x: x['priority_score'], reverse=True)
        
        print(f"Agent discovered {len(errors)} errors, prioritized by intelligence")
        return errors
    
    def calculate_priority_score(self, error_row: Dict[str, str]) -> float:
        """Agent calculates priority score for error processing"""
        
        score = 0.0
        
        # Amount factor (higher amounts = higher priority)
        amount = float(error_row.get('amount', 0))
        score += min(amount / 100, 5.0)  # Max 5 points for amount
        
        # Age factor (older errors = higher priority)
        try:
            error_date = datetime.strptime(error_row['date_processed'], '%Y-%m-%d')
            days_old = (datetime.now() - error_date).days
            score += min(days_old * 0.5, 3.0)  # Max 3 points for age
        except:
            score += 1.0  # Default for date parsing issues
        
        # Error type factor (agent knows some types are easier)
        if "missing" in error_row.get('error_type', '').lower():
            score += 2.0  # Agent prefers errors it can handle well
        
        # Vendor factor (known vendors get slight boost)
        vendor = error_row.get('vendor_name', '')
        if vendor in self.intelligence.knowledge_base.get("vendor_preferences", {}):
            score += 0.5
        
        return score
    
    def intelligent_analysis(self, error_data: Dict[str, str]) -> AnalysisResult:
        """Perform intelligent analysis of single error"""
        
        start_time = time.time()
        
        self.log_state_change(AgentState.DECIDING, f"Analyzing {error_data['invoice_id']}")
        
        # Read EDI file
        edi_path = self.edi_folder / error_data['edi_file_path']
        with open(edi_path, 'r', encoding='utf-8') as file:
            edi_content = file.read().strip()
        
        # Get intelligent strategy analysis
        strategy_analysis = self.intelligence.analyze_correction_strategy(
            error_data['error_type'], 
            error_data['vendor_name'], 
            edi_content
        )
        
        selected_strategy = strategy_analysis["selected_strategy"]
        
        # Build correction based on agent's decision
        correction = {
            "field": "BIG02",
            "issue": "Missing invoice number in BIG segment",
            "original_value": None,
            "corrected_value": selected_strategy["result"],
            "source": selected_strategy["method"],
            "confidence": selected_strategy["confidence"],
            "agent_strategy": selected_strategy["method"],
            "alternatives_considered": len(strategy_analysis["all_strategies"])
        }
        
        processing_time = time.time() - start_time
        
        # Generate decision factors
        decision_factors = [
            f"Selected strategy: {selected_strategy['method']}",
            f"Confidence level: {selected_strategy['confidence']:.0%}",
            strategy_analysis["decision_reasoning"]
        ]
        
        alternatives = [s["method"] for s in strategy_analysis["all_strategies"] 
                       if s["method"] != selected_strategy["method"]]
        
        result = AnalysisResult(
            invoice_id=selected_strategy["result"],
            original_invoice_id=error_data['invoice_id'],
            vendor=error_data['vendor_name'],
            amount=float(error_data['amount']),
            status="analyzed",
            corrections=[correction],
            correction_summary=f"Agent decision: {selected_strategy['result']} using {selected_strategy['method']}",
            agent_reasoning=strategy_analysis["decision_reasoning"],
            confidence_score=selected_strategy["confidence"],
            decision_factors=decision_factors,
            alternative_solutions=alternatives,
            timestamp=datetime.now().isoformat(),
            processing_time=processing_time
        )
        
        return result
    
    def autonomous_learning_cycle(self, results: List[AnalysisResult]):
        """Agent learns from its analysis results"""
        
        self.log_state_change(AgentState.LEARNING, f"Learning from {len(results)} analyses")
        
        for result in results:
            # Simulate outcome (in real system, this would come from external feedback)
            simulated_success = result.confidence_score > 0.8 and random.random() > 0.1
            feedback_score = result.confidence_score + random.uniform(-0.1, 0.1)
            
            historical_result = HistoricalResult(
                correction_type="missing_big02",
                confidence_used=result.confidence_score,
                success=simulated_success,
                processing_time=result.processing_time,
                feedback_score=max(0.0, min(1.0, feedback_score)),
                timestamp=result.timestamp
            )
            
            self.intelligence.learn_from_result(historical_result)
        
        print(f"Agent learned from {len(results)} corrections")
        print(f"Current success rate: {self.intelligence.learning_metrics.success_rate:.1%}")
        print(f"Knowledge base updated: {self.intelligence.learning_metrics.last_learning_update}")
    
    def run_autonomous_session(self):
        """Run complete autonomous analysis session"""
        
        print("\n" + "="*60)
        print("AUTONOMOUS EDI ANALYSIS AGENT - INTELLIGENT SESSION")
        print("="*60)
        
        self.log_state_change(AgentState.INITIALIZING, "Starting intelligent session")
        
        # Autonomous error discovery
        prioritized_errors = self.autonomous_error_discovery()
        
        if not prioritized_errors:
            print("\nAgent found no pending errors to process")
            return
        
        results = []
        
        # Process errors autonomously
        for error_item in prioritized_errors:
            error_data = error_item['data']
            priority = error_item['priority_score']
            
            print(f"\n--- Processing Priority {priority:.1f} Error ---")
            print(f"Invoice: {error_data['invoice_id']}")
            print(f"Vendor: {error_data['vendor_name']}")
            print(f"Type: {error_data['error_type']}")
            
            # Perform intelligent analysis
            if "missing" in error_data['error_type'].lower() and "invoice" in error_data['error_type'].lower():
                result = self.intelligent_analysis(error_data)
                results.append(result)
                
                print(f"Agent Decision: {result.correction_summary}")
                print(f"Reasoning: {result.agent_reasoning}")
                print(f"Confidence: {result.confidence_score:.0%}")
                print(f"Processing Time: {result.processing_time:.3f}s")
                
                # Save individual result
                output_file = f"analysis_{result.invoice_id.replace('-', '_')}.json"
                with open(output_file, 'w') as f:
                    json.dump(asdict(result), f, indent=2)
                print(f"Saved analysis: {output_file}")
                
            else:
                print("Agent cannot process this error type yet")
        
        # Learning phase
        if results:
            self.autonomous_learning_cycle(results)
        
        # Session summary
        session_time = (datetime.now() - self.session_start).total_seconds()
        
        self.log_state_change(AgentState.IDLE, "Session complete")
        
        print(f"\n--- AGENT SESSION SUMMARY ---")
        print(f"Errors processed: {len(results)}")
        print(f"Session duration: {session_time:.1f}s")
        print(f"Average processing time: {sum(r.processing_time for r in results)/len(results):.3f}s" if results else "N/A")
        print(f"Agent intelligence updated: {len(self.intelligence.historical_results)} total experiences")


def main():
    """Main execution"""
    
    agent = EDIAnalysisAgent(
        errors_csv="sample_errors.csv",
        edi_folder="edi_files"
    )
    
    agent.run_autonomous_session()


if __name__ == "__main__":
    main()