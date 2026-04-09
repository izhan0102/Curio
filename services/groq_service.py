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
            for i, source in enumerate(sources[:5]):  # Reduced to 5 sources
                sources_summary.append(f"{i+1}. {source.get('title', 'Unknown')[:80]}... ({source.get('year', 'N/A')})")
            
            sources_text = "\n".join(sources_summary)
            
            conversation_history = []
            full_report = ""
            
            # Adjust word counts based on research type
            if research_type == 'light':
                intro_words = "600-800"
                intro_tokens = 1500
                findings_words = "400-500"
                findings_tokens = 1000
                debates_words = "300-400"
                debates_tokens = 800
                future_words = "300-400"
                future_tokens = 800
            else:
                intro_words = "1200-1500"
                intro_tokens = 2500
                findings_words = "700-900"
                findings_tokens = 1800
                debates_words = "500-700"
                debates_tokens = 1500
                future_words = "500-700"
                future_tokens = 1500
            
            # Part 1: Introduction and Background
            print("Generating Part 1: Introduction and Background...")
            part1_prompt = f"""Write a comprehensive Introduction and Background on: "{topic}"

Write {intro_words} words covering:
- What is {topic}? (detailed explanation)
- Why is it important? (real-world impact and significance)
- Historical context and evolution
- Current state of the field
- Key concepts and terminology

Use markdown with ## INTRODUCTION and ## BACKGROUND headers.
Use <sup>[🔗](url)</sup> for citations.
Focus on WHY this research matters and its practical implications."""

            conversation_history.append({"role": "user", "content": part1_prompt})
            
            response1 = self.client.chat.completions.create(
                messages=conversation_history,
                model=self.model,
                temperature=0.4,
                max_tokens=intro_tokens
            )
            
            part1 = response1.choices[0].message.content
            conversation_history.append({"role": "assistant", "content": part1})
            full_report += part1 + "\n\n"
            
            # Part 2: Key Findings and Trends
            print("Generating Part 2: Key Findings and Trends...")
            part2_prompt = f"""Continue the literature review on "{topic}". Write Key Findings and Research Trends ({findings_words} words).

Cover:
- Major discoveries and breakthroughs (explain their significance)
- Most important contributions to the field
- Current research directions and momentum
- Emerging patterns and future trajectories

Use ## KEY FINDINGS and ## RESEARCH TRENDS headers.
Use <sup>[🔗](url)</sup> for citations.
Focus on WHAT MATTERS MOST and why these findings are significant for the field."""

            conversation_history.append({"role": "user", "content": part2_prompt})
            
            response2 = self.client.chat.completions.create(
                messages=conversation_history,
                model=self.model,
                temperature=0.4,
                max_tokens=findings_tokens
            )
            
            part2 = response2.choices[0].message.content
            conversation_history.append({"role": "assistant", "content": part2})
            full_report += part2 + "\n\n"
            
            # Part 3: Research Gaps and Debates
            print("Generating Part 3: Research Gaps and Debates...")
            part3_prompt = f"""Continue the literature review on "{topic}". Write Research Gaps and Debates ({debates_words} words).

Cover:
- **What's Missing**: Identify specific unexplored areas, unanswered questions, and gaps in current research
- **Ongoing Debates**: Discuss conflicting findings and different schools of thought
- **Unresolved Questions**: Highlight what the field still needs to understand
- **Opportunities**: Where should future research focus?

Use ## RESEARCH GAPS and ## DEBATES AND CONTRADICTIONS headers.
Use <sup>[🔗](url)</sup> for citations.
Be specific about what's missing and why it matters."""

            conversation_history.append({"role": "user", "content": part3_prompt})
            
            response3 = self.client.chat.completions.create(
                messages=conversation_history,
                model=self.model,
                temperature=0.4,
                max_tokens=debates_tokens
            )
            
            part3 = response3.choices[0].message.content
            conversation_history.append({"role": "assistant", "content": part3})
            full_report += part3 + "\n\n"
            
            # Part 4: Insights and Recommendations
            print("Generating Part 4: Insights and Recommendations...")
            part4_prompt = f"""Complete the literature review on "{topic}". Write Insights and Recommendations ({future_words} words).

Cover:
- **Key Insights**: 3-5 most important takeaways from this research landscape
- **Decision Guidance**: What should researchers/practitioners do with this knowledge?
- **Future Directions**: Promising research areas and opportunities
- **Recommended Actions**: Specific next steps for advancing the field

Use ## KEY INSIGHTS, ## FUTURE DIRECTIONS, and ## CONCLUSION headers.
Use <sup>[🔗](url)</sup> for citations.
Provide ACTIONABLE insights and clear guidance for decision-making."""

            conversation_history.append({"role": "user", "content": part4_prompt})
            
            response4 = self.client.chat.completions.create(
                messages=conversation_history,
                model=self.model,
                temperature=0.4,
                max_tokens=future_tokens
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
            
            prompt = f"""Analyze these {len(condensed)} research sources in detail:

{json.dumps(condensed, indent=2)}

Provide comprehensive analysis in this EXACT format:

## RESEARCH CLUSTERS
Identify 4-6 main topic clusters/themes with detailed descriptions (2-3 sentences each). Explain what each cluster represents and why it's important.

## KEY PAPERS
List the 5-7 most influential papers with detailed descriptions (2-3 sentences each) of their specific contributions and impact. Explain WHY each paper is important.

## WHAT'S IMPORTANT
Identify the 3-5 most critical findings, breakthroughs, or concepts that define this field. Explain why these matter and their real-world implications.

## WHAT'S MISSING
Identify 3-5 significant research gaps, unexplored areas, or questions that remain unanswered. Be specific about what needs investigation.

## RECOMMENDED READING PATH
Suggest 5-7 papers to read in order, explaining why each is essential and how they build on each other. Create a learning pathway.

## DEBATES AND CONTRADICTIONS
Discuss specific conflicting findings, ongoing debates, or different approaches in the field (3-4 paragraphs). Be specific about disagreements.

IMPORTANT: When mentioning specific papers or sources, use this format: <sup>[🔗](source_url)</sup>
Example: "This paper<sup>[🔗](https://example.com/paper)</sup> presents groundbreaking findings."

Use markdown formatting. Make this detailed and comprehensive (800-1000 words total)."""
            
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.4,
                max_tokens=2500
            )
            
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Error analyzing sources: {str(e)}")
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.4,
                max_tokens=2500
            )
            
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Error analyzing sources: {str(e)}")