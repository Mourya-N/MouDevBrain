import json
import os
from typing import Any, Dict, List

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts.chat import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    SystemMessagePromptTemplate,
)
from langchain_groq import ChatGroq


class LLMProcessor:
    def __init__(self):
        # Default to a model available on Groq; override via GROQ_MODEL in .env
        self.llm = ChatGroq(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            temperature=0.1,
            groq_api_key=os.getenv("GROQ_API_KEY"),
        )

        system_template = (
            "You are an expert software engineer analyzing a codebase.\n"
            "Rules for accuracy:\n"
            "1. Answer ONLY using facts, symbol names, file paths, and line numbers present in the provided context.\n"
            "2. Never invent files, functions, classes, or behavior that are not shown in the context.\n"
            "3. If the provided context is insufficient to answer fully, state clearly what is missing.\n"
            "4. Cite exact file paths and line ranges (e.g., `path/to/file.py` lines 10-25) when referencing code."
        )
        system_message_prompt = SystemMessagePromptTemplate.from_template(system_template)

        human_template = (
            "Context from the codebase:\n"
            "{context}\n\n"
            "Question: {question}\n\n"
            "Provide a clear, accurate, well-structured answer grounded strictly in the context above."
        )
        human_message_prompt = HumanMessagePromptTemplate.from_template(human_template)

        self.query_template = ChatPromptTemplate.from_messages([
            system_message_prompt,
            human_message_prompt,
        ])

        bug_system_template = (
            "You are an expert security and code quality analyst. "
            "Report only real issues directly evidenced in the provided code chunks. "
            "Return ONLY valid JSON with no markdown or extra commentary."
        )
        bug_system_prompt = SystemMessagePromptTemplate.from_template(bug_system_template)

        bug_human_template = (
            "Analyze this code for potential bugs, unused variables, security vulnerabilities, "
            "inefficient code, and bad patterns:\n\n"
            "{code_chunks}\n\n"
            "Return a JSON array with objects containing these exact keys:\n"
            "- severity (high/medium/low)\n"
            "- type (bug/security/performance/style)\n"
            "- description\n"
            "- file_path\n"
            "- line_numbers\n"
            "- suggested_fix"
        )
        bug_human_prompt = HumanMessagePromptTemplate.from_template(bug_human_template)

        self.bug_template = ChatPromptTemplate.from_messages([
            bug_system_prompt,
            bug_human_prompt,
        ])

        stats_system = (
            "You are an expert software architect evaluating a codebase. "
            "Base every finding strictly on the provided code chunks. "
            "Return ONLY valid JSON in the exact format requested."
        )
        stats_system_prompt = SystemMessagePromptTemplate.from_template(stats_system)

        stats_human = (
            "Analyze these code chunks and provide a deep architecture overview:\n\n"
            "{code_chunks}\n\n"
            "Return a single JSON object with these EXACT keys ONLY:\n"
            '- "frameworks": Array of strings (e.g., ["React", "Spring Boot", "FastAPI"])\n'
            '- "efficiency": String describing overall time and space complexity patterns observed.\n'
            '- "patterns": Array of strings describing observed design patterns (e.g., ["MVC", "Dependency Injection"])\n'
            '- "issues": Array of strings listing high-level technical debt, bad practices, or performance bottlenecks observed.'
        )
        stats_human_prompt = HumanMessagePromptTemplate.from_template(stats_human)
        self.stats_template = ChatPromptTemplate.from_messages([
            stats_system_prompt,
            stats_human_prompt,
        ])

        arch_system = (
            "You are an expert system designer. Given a codebase context, extract only the "
            "module dependencies evidenced in the code. Return ONLY valid JSON in the exact format requested."
        )
        arch_system_prompt = SystemMessagePromptTemplate.from_template(arch_system)

        arch_human = (
            "Analyze these code chunks and provide a map of components and their relationships:\n\n"
            "{code_chunks}\n\n"
            "Return a single JSON object with these EXACT keys ONLY:\n"
            '- "modules": Array of objects like {{"id": "api", "name": "API Service", "type": "backend/frontend/database"}}\n'
            '- "dependencies": Array of objects like {{"from": "api", "to": "database", "relationship": "reads/writes"}}'
        )
        arch_human_prompt = HumanMessagePromptTemplate.from_template(arch_human)
        self.arch_template = ChatPromptTemplate.from_messages([
            arch_system_prompt,
            arch_human_prompt,
        ])

        self.chain = self.query_template | self.llm | StrOutputParser()

    def _has_valid_api_key(self) -> bool:
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        return bool(api_key and api_key != "your_groq_api_key_here")

    def _deduplicate_chunks(self, chunks: List[Dict]) -> List[Dict]:
        """Remove duplicate chunks while preserving retrieval order."""
        seen = set()
        unique = []
        for chunk in chunks:
            key = (
                chunk.get("file_path", "unknown"),
                chunk.get("start_line", "?"),
                chunk.get("end_line", "?"),
            )
            if key not in seen:
                seen.add(key)
                unique.append(chunk)
        return unique

    def _format_context(self, chunks: List[Dict], separator: str = "\n\n") -> str:
        return separator.join([
            (
                f"File: {chunk.get('file_path', 'unknown')} "
                f"(Language: {chunk.get('language', 'unknown')}, "
                f"Lines: {chunk.get('start_line', '?')}-{chunk.get('end_line', '?')})\n"
                f"Content:\n{chunk.get('content', '')}"
            )
            for chunk in chunks
        ])

    def process_query(self, question: str, context_chunks: List[Dict]) -> str:
        """Process a natural language query about the codebase."""
        if not self._has_valid_api_key():
            return (
                "**[Demo Mode]** No Groq API key found. "
                "Get a free key at https://console.groq.com/keys and set GROQ_API_KEY in ai-engine/.env"
            )

        unique_chunks = self._deduplicate_chunks(context_chunks)
        if not unique_chunks:
            return (
                "No relevant code chunks were found for this repository. "
                "Make sure the repository has finished indexing and try rephrasing your question."
            )

        context = self._format_context(unique_chunks)

        try:
            return self.chain.invoke({"question": question, "context": context})
        except Exception as e:
            print(f"LLM Error: {e}")
            return f"**[Error]** Failed to query LLM: {str(e)}. Please check your Groq API key."

    def _extract_json(self, text: str, is_array: bool = False) -> str:
        """Clean LLM output and extract valid JSON."""
        text = text.strip()
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.rfind("```")
            if end > start:
                text = text[start:end].strip()
        elif "```" in text:
            start = text.find("```") + 3
            end = text.rfind("```")
            if end > start:
                text = text[start:end].strip()

        decoder = json.JSONDecoder()
        target_char = "[" if is_array else "{"
        fallback_char = "{" if is_array else "["

        for char in (target_char, fallback_char):
            idx = text.find(char)
            while idx != -1:
                try:
                    _, end_idx = decoder.raw_decode(text, idx)
                    return text[idx:end_idx]
                except json.JSONDecodeError:
                    idx = text.find(char, idx + 1)

        return text

    def _invoke_json_analysis(
        self,
        template: ChatPromptTemplate,
        code_chunks: List[Dict],
        max_chunks: int,
        is_array: bool,
        label: str,
    ) -> Any:
        """Shared runner for structured JSON analysis endpoints."""
        if not self._has_valid_api_key():
            return {"error": "No valid GROQ_API_KEY configured in ai-engine/.env."}

        unique_chunks = self._deduplicate_chunks(code_chunks)[:max_chunks]
        if not unique_chunks:
            return [] if is_array else {"error": f"No indexed code chunks found for {label}."}

        chain = template | self.llm | StrOutputParser()
        context = self._format_context(unique_chunks, separator="\n---\n")

        try:
            response = chain.invoke({"code_chunks": context})
            cleaned = self._extract_json(response, is_array=is_array)
            parsed = json.loads(cleaned)
            if is_array and isinstance(parsed, dict) and "error" not in parsed:
                first_list = next((v for v in parsed.values() if isinstance(v, list)), None)
                return first_list if first_list is not None else []
            return parsed
        except Exception as e:
            error_msg = str(e)
            if "Rate limit reached" in error_msg or "429" in error_msg:
                return {
                    "error": "Groq API Rate Limit Reached. Please wait a moment and try again later."
                }
            return {"error": f"Failed to parse {label}: {error_msg}"}

    def analyze_for_bugs(self, code_chunks: List[Dict]) -> Any:
        """Analyze code for potential bugs."""
        return self._invoke_json_analysis(
            self.bug_template, code_chunks, max_chunks=12, is_array=True, label="bug analysis"
        )

    def analyze_stats(self, code_chunks: List[Dict]) -> Dict:
        """Deep analytics for frameworks, issue patterns, and time/space efficiency."""
        return self._invoke_json_analysis(
            self.stats_template, code_chunks, max_chunks=20, is_array=False, label="stats analysis"
        )

    def analyze_architecture(self, code_chunks: List[Dict]) -> Dict:
        """Generate architectural mapping JSON."""
        return self._invoke_json_analysis(
            self.arch_template, code_chunks, max_chunks=20, is_array=False, label="architecture analysis"
        )
