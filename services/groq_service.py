import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class GroqService:
    def __init__(self):
        self.client = Groq(
            api_key=os.getenv('GROQ_API_KEY')
        )
        self.model = "openai/gpt-oss-20b"
    
    def summarize_text(self, text, max_length=500):
        """Summarize given text"""
        try:
            # Limit input text to avoid token issues
            text_sample = text[:6000] if len(text) > 6000 else text
            
            prompt = f"Summarize this research paper concisely (200-300 words):\n\n{text_sample}"
            
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.3,
                max_tokens=max_length
            )
            
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Error summarizing text: {str(e)}")
    
    def elaborate_topic(self, topic):
        """Elaborate on a research topic to create search queries"""
        try:
            prompt = f"Given the research topic '{topic}', provide a brief 2-3 sentence elaboration explaining what this topic is about and why it's important."
            
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.5,
                max_tokens=300
            )
            
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Error elaborating topic: {str(e)}")
    
    def generate_research_report(self, data, research_type='light'):
        """Generate comprehensive research report from collected data in parts"""
        try:
            # Parse data
            import json
            data_dict = json.loads(data) if isinstance(data, str) else data
            
            topic = data_dict.get('topic', 'Unknown')
            sources = data_dict.get('sources', [])[:10]  # Limit sources
            
            # Create condensed sources summary
            sources_summary = []
            for i, source in enumerate(sources[:10]):
                sources_summary.append(f"{i+1}. {source.get('title', 'Unknown')} ({source.get('year', 'N/A')}) - {source.get('abstract', '')[:150]}...")
            
            sources_text = "\n".join(sources_summary)
            
            conversation_history = []
            full_report = ""
            
            # Part 1: Introduction and Background (LONGEST SECTION)
            print("Generating Part 1: Introduction and Background...")
            part1_prompt = f"""You are an expert research analyst writing a comprehensive literature review on: "{topic}"

Sources available:
{sources_text}

Write a DETAILED Introduction and Background section (800-1000 words). This should be the LONGEST and most comprehensive part.

Include:
- What is {topic}? (detailed explanation)
- Why is it important?
- Historical context and evolution
- Current state of the field
- Key concepts and terminology

Use markdown formatting:
## INTRODUCTION

## BACKGROUND

Use **bold** for emphasis, bullet points with -, and proper paragraphs."""

            conversation_history.append({"role": "user", "content": part1_prompt})
            
            response1 = self.client.chat.completions.create(
                messages=conversation_history,
                model=self.model,
                temperature=0.4,
                max_tokens=2500
            )
            
            part1 = response1.choices[0].message.content
            conversation_history.append({"role": "assistant", "content": part1})
            full_report += part1 + "\n\n"
            
            # Part 2: Key Findings and Trends
            print("Generating Part 2: Key Findings and Trends...")
            part2_prompt = f"""Continue the literature review. Now write the Key Findings and Research Trends sections (500-600 words).

Based on these sources:
{sources_text}

Include:
- Major discoveries and contributions
- Current research directions
- Emerging patterns

Use markdown:
## KEY FINDINGS

## RESEARCH TRENDS

Do NOT repeat what you already wrote in Introduction/Background."""

            conversation_history.append({"role": "user", "content": part2_prompt})
            
            response2 = self.client.chat.completions.create(
                messages=conversation_history,
                model=self.model,
                temperature=0.4,
                max_tokens=1500
            )
            
            part2 = response2.choices[0].message.content
            conversation_history.append({"role": "assistant", "content": part2})
            full_report += part2 + "\n\n"
            
            # Part 3: Contradictions and Gaps
            print("Generating Part 3: Contradictions and Research Gaps...")
            part3_prompt = f"""Continue the literature review. Now write Contradictions and Research Gaps sections (400-500 words).

Based on the sources, identify:
- Conflicting findings (be specific about which papers disagree)
- Underexplored areas
- Missing research combinations

Use markdown:
## CONTRADICTIONS AND DEBATES

## RESEARCH GAPS

Do NOT repeat previous content."""

            conversation_history.append({"role": "user", "content": part3_prompt})
            
            response3 = self.client.chat.completions.create(
                messages=conversation_history,
                model=self.model,
                temperature=0.4,
                max_tokens=1200
            )
            
            part3 = response3.choices[0].message.content
            conversation_history.append({"role": "assistant", "content": part3})
            full_report += part3 + "\n\n"
            
            # Part 4: Future Directions and Conclusion
            print("Generating Part 4: Future Directions and Conclusion...")
            part4_prompt = f"""Complete the literature review with Future Directions and Conclusion (300-400 words).

Include:
- Promising research areas
- Potential applications
- Final synthesis

Use markdown:
## FUTURE DIRECTIONS

## CONCLUSION

Do NOT repeat previous content. Provide a strong conclusion."""

            conversation_history.append({"role": "user", "content": part4_prompt})
            
            response4 = self.client.chat.completions.create(
                messages=conversation_history,
                model=self.model,
                temperature=0.4,
                max_tokens=1000
            )
            
            part4 = response4.choices[0].message.content
            full_report += part4
            
            print("Report generation completed!")
            return full_report
            
        except Exception as e:
            raise Exception(f"Error generating report: {str(e)}")
    
    def analyze_sources(self, sources):
        """Analyze and synthesize multiple sources"""
        try:
            # Limit sources to avoid token issues
            import json
            sources_list = json.loads(sources) if isinstance(sources, str) else sources
            
            # Create condensed version
            condensed = []
            for i, source in enumerate(sources_list[:10]):
                condensed.append({
                    'title': source.get('title', 'Unknown'),
                    'year': source.get('year', 'N/A'),
                    'source': source.get('source', 'Unknown')
                })
            
            prompt = f"""Analyze these {len(condensed)} research sources:

{json.dumps(condensed, indent=2)}

Provide analysis in this EXACT format:

## KEY PAPERS
List the 5 most influential papers with brief descriptions.

## RESEARCH CLUSTERS
Identify 3-5 main topic clusters/themes.

## CONTRADICTIONS
List specific conflicting findings (if any patterns emerge).

## RESEARCH GAPS
Identify underexplored areas.

Use markdown formatting. Keep it concise (400-500 words total)."""
            
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.4,
                max_tokens=1200
            )
            
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Error analyzing sources: {str(e)}")

