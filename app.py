import os
import json
import re
from datetime import datetime
import streamlit as st
import google.generativeai as genai
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

# ============================
# API Key Setup
# ============================
API_KEY = "AIzaSyBQgtHlUiDgUwyR96lzI_DyBCsmxfmPIuw"   # 🔑 Replace with your Gemini API key
genai.configure(api_key=API_KEY)
MODEL_NAME = "gemini-1.5-flash"

# ============================
# Language Configuration
# ============================
SUPPORTED_LANGUAGES = {
    "English": "en",
    "Telugu": "te", 
    "Hindi": "hi",
    "Tamil": "ta",
    "Kannada": "kn"
}

# Language-specific UI text
UI_TEXT = {
    "English": {
        "title": "👩‍⚖️ Indian Legal Advisor Chatbot",
        "subtitle": "Get interactive legal guidance in your preferred language",
        "language_select": "Select Your Language:",
        "query_placeholder": "Describe your legal issue in detail...",
        "query_label": "📝 Your Legal Query:",
        "analyzing": "Analyzing your case with AI legal expertise...",
        "clear_chat": "🔁 Clear Chat",
        "send": "Send",
        "case_analysis": "📊 Case Analysis:",
        "applicable_sections": "📜 Applicable Legal Sections:",
        "evidence_suggestions": "📂 Evidence to Collect:",
        "next_steps": "🎯 Recommended Actions:",
        "case_type": "🧠 Case Classification:",
        "confidence": "🎯 Analysis Confidence:",
        "legal_reasoning": "⚖️ Legal Reasoning:",
        "punishment_details": "⚔️ Punishment Details:",
        "document_draft": "📝 Document Draft:",
        "disclaimer": "⚠️ Disclaimer: This is AI-generated legal guidance. Please consult a qualified lawyer for official legal advice.",
        "follow_up": "I need more details to provide better legal guidance. Please answer:",
        "generating_solution": "🔍 Generating comprehensive legal solution...",
        "final_analysis": "📋 Final Legal Analysis & Recommendations"
    },
    "Telugu": {
        "title": "👩‍⚖️ భారతీయ న్యాయ సలహాదారు చాట్‌బాట్",
        "subtitle": "మీ ఇష్ట భాషలో ఇంటరాక్టివ్ న్యాయ మార్గదర్శనం పొందండి",
        "language_select": "మీ భాషను ఎంచుకోండి:",
        "query_placeholder": "మీ న్యాయ సమస్యను వివరంగా వర్ణించండి...",
        "query_label": "📝 మీ న్యాయ ప్రశ్న:",
        "analyzing": "AI న్యాయ నిపుణతతో మీ కేసును విశ్లేషిస్తోంది...",
        "clear_chat": "🔁 చాట్ క్లియర్ చేయండి",
        "send": "పంపండి",
        "case_analysis": "📊 కేసు విశ్లేషణ:",
        "applicable_sections": "📜 వర్తించే న్యాయ విభాగాలు:",
        "evidence_suggestions": "📂 సేకరించవలసిన సాక్ష్యాలు:",
        "next_steps": "🎯 సిఫార్సు చేయబడిన చర్యలు:",
        "case_type": "🧠 కేసు వర్గీకరణ:",
        "confidence": "🎯 విశ్లేషణ విశ్వాసం:",
        "legal_reasoning": "⚖️ న్యాయ తర్కం:",
        "punishment_details": "⚔️ శిక్ష వివరాలు:",
        "document_draft": "📝 పత్రం డ్రాఫ్ట్:",
        "disclaimer": "⚠️ నిరాకరణ: ఇది AI-ఉత్పన్న న్యాయ మార్గదర్శనం. అధికారిక న్యాయ సలహా కోసం దయచేసి అర్హత కలిగిన న్యాయవాదిని సంప్రదించండి.",
        "follow_up": "మెరుగైన న్యాయ మార్గదర్శనం అందించడానికి మరిన్ని వివరాలు కావాలి. దయచేసి సమాధానం ఇవ్వండి:",
        "generating_solution": "🔍 సమగ్ర న్యాయ పరిష్కారాన్ని రూపొందిస్తోంది...",
        "final_analysis": "📋 చివరి న్యాయ విశ్లేషణ మరియు సిఫార్సులు"
    },
    "Hindi": {
        "title": "👩‍⚖️ भारतीय कानूनी सलाहकार चैटबॉट",
        "subtitle": "अपनी पसंदीदा भाषा में इंटरैक्टिव कानूनी मार्गदर्शन प्राप्त करें",
        "language_select": "अपनी भाषा चुनें:",
        "query_placeholder": "अपनी कानूनी समस्या का विस्तार से वर्णन करें...",
        "query_label": "📝 आपका कानूनी प्रश्न:",
        "analyzing": "AI कानूनी विशेषज्ञता के साथ आपके मामले का विश्लेषण कर रहे हैं...",
        "clear_chat": "🔁 चैट साफ़ करें",
        "send": "भेजें",
        "case_analysis": "📊 मामले का विश्लेषण:",
        "applicable_sections": "📜 लागू कानूनी धाराएं:",
        "evidence_suggestions": "📂 एकत्र करने योग्य सबूत:",
        "next_steps": "🎯 अनुशंसित कार्य:",
        "case_type": "🧠 मामले का वर्गीकरण:",
        "confidence": "🎯 विश्लेषण विश्वास:",
        "legal_reasoning": "⚖️ कानूनी तर्क:",
        "punishment_details": "⚔️ सजा विवरण:",
        "document_draft": "📝 दस्तावेज़ मसौदा:",
        "disclaimer": "⚠️ अस्वीकरण: यह AI-जनित कानूनी मार्गदर्शन है। आधिकारिक कानूनी सलाह के लिए कृपया एक योग्य वकील से सलाह लें।",
        "follow_up": "बेहतर कानूनी मार्गदर्शन प्रदान करने के लिए मुझे और विवरण चाहिए। कृपया उत्तर दें:",
        "generating_solution": "🔍 व्यापक कानूनी समाधान तैयार कर रहे हैं...",
        "final_analysis": "📋 अंतिम कानूनी विश्लेषण और सिफारिशें"
    },
    "Tamil": {
        "title": "👩‍⚖️ இந்திய சட்ட ஆலோசகர் சாட்போட்",
        "subtitle": "உங்கள் விருப்பமான மொழியில் ஊடாடும் சட்ட வழிகாட்டுதல் பெறுங்கள்",
        "language_select": "உங்கள் மொழியைத் தேர்ந்தெடுக்கவும்:",
        "query_placeholder": "உங்கள் சட்டச் சிக்கலை விரிவாக விவரிக்கவும்...",
        "query_label": "📝 உங்கள் சட்ட வினா:",
        "analyzing": "AI சட்ட நிபுணத்துவத்துடன் உங்கள் வழக்கை பகுப்பாய்வு செய்கிறது...",
        "clear_chat": "🔁 அரட்டையை அழிக்கவும்",
        "send": "அனுப்பு",
        "case_analysis": "📊 வழக்கு பகுப்பாய்வு:",
        "applicable_sections": "📜 பொருந்தும் சட்டப் பிரிவுகள்:",
        "evidence_suggestions": "📂 சேகரிக்க வேண்டிய ஆதாரங்கள்:",
        "next_steps": "🎯 பரிந்துரைக்கப்பட்ட நடவடிக்கைகள்:",
        "case_type": "🧠 வழக்கு வகைப்படுத்தல்:",
        "confidence": "🎯 பகுப்பாய்வு நம்பிக்கை:",
        "legal_reasoning": "⚖️ சட்ட தர்க்கம்:",
        "punishment_details": "⚔️ தண்டனை விவரங்கள்:",
        "document_draft": "📝 ஆவணம் வரைவு:",
        "disclaimer": "⚠️ மறுப்பு: இது AI-உருவாக்கிய சட்ட வழிகாட்டுதலாகும். அதிகாரப்பூர்வ சட்ட ஆலோசனைக்கு தயவுசெய்து தகுதிவாய்ந்த வழக்கறிஞரைக் கலந்தாலோசிக்கவும்.",
        "follow_up": "சிறந்த சட்ட வழிகாட்டுதல் அளிக்க எனக்கு மேலும் விவரங்கள் தேவை. தயவுசெய்து பதிலளியுங்கள்:",
        "generating_solution": "🔍 விரிவான சட்ட தீர்வை உருவாக்குகிறது...",
        "final_analysis": "📋 இறுதி சட்ட பகுப்பாய்வு மற்றும் பரிந்துரைகள்"
    },
    "Kannada": {
        "title": "👩‍⚖️ ಭಾರತೀಯ ಕಾನೂನು ಸಲಹೆಗಾರ ಚಾಟ್‌ಬಾಟ್",
        "subtitle": "ನಿಮ್ಮ ಆದ್ಯತೆಯ ಭಾಷೆಯಲ್ಲಿ ಸಂವಾದಾತ್ಮಕ ಕಾನೂನು ಮಾರ್ಗದರ್ಶನ ಪಡೆಯಿರಿ",
        "language_select": "ನಿಮ್ಮ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ:",
        "query_placeholder": "ನಿಮ್ಮ ಕಾನೂನು ಸಮಸ್ಯೆಯನ್ನು ವಿಸ್ತರವಾಗಿ ವಿವರಿಸಿ...",
        "query_label": "📝 ನಿಮ್ಮ ಕಾನೂನು ಪ್ರಶ್ನೆ:",
        "analyzing": "AI ಕಾನೂನು ಪರಿಣತಿಯೊಂದಿಗೆ ನಿಮ್ಮ ಪ್ರಕರಣವನ್ನು ವಿಶ್ಲೇಷಿಸುತ್ತಿದೆ...",
        "clear_chat": "🔁 ಚಾಟ್ ತೆರವುಗೊಳಿಸಿ",
        "send": "ಕಳುಹಿಸಿ",
        "case_analysis": "📊 ಪ್ರಕರಣ ವಿಶ್ಲೇಷಣೆ:",
        "applicable_sections": "📜 ಅನ್ವಯಿಸುವ ಕಾನೂನು ವಿಭಾಗಗಳು:",
        "evidence_suggestions": "📂 ಸಂಗ್ರಹಿಸಬೇಕಾದ ಸಾಕ್ಷ್ಯಗಳು:",
        "next_steps": "🎯 ಶಿಫಾರಸು ಮಾಡಿದ ಕ್ರಮಗಳು:",
        "case_type": "🧠 ಪ್ರಕರಣದ ವರ್ಗೀಕರಣ:",
        "confidence": "🎯 ವಿಶ್ಲೇಷಣೆ ವಿಶ್ವಾಸ:",
        "legal_reasoning": "⚖️ ಕಾನೂನು ತರ್ಕ:",
        "punishment_details": "⚔️ ಶಿಕ್ಷೆಯ ವಿವರಗಳು:",
        "document_draft": "📝 ದಾಖಲೆ ಕರಡು:",
        "disclaimer": "⚠️ ನಿರಾಕರಣೆ: ಇದು AI-ರಚಿತ ಕಾನೂನು ಮಾರ್ಗದರ್ಶನವಾಗಿದೆ. ಅಧಿಕೃತ ಕಾನೂನು ಸಲಹೆಗಾಗಿ ದಯವಿಟ್ಟು ಅರ್ಹ ವಕೀಲರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
        "follow_up": "ಉತ್ತಮ ಕಾನೂನು ಮಾರ್ಗದರ್ಶನ ನೀಡಲು ನನಗೆ ಹೆಚ್ಚಿನ ವಿವರಗಳು ಬೇಕು. ದಯವಿಟ್ಟು ಉತ್ತರಿಸಿ:",
        "generating_solution": "🔍 ಸಮಗ್ರ ಕಾನೂನು ಪರಿಹಾರವನ್ನು ರೂಪಿಸುತ್ತಿದೆ...",
        "final_analysis": "📋 ಅಂತಿಮ ಕಾನೂನು ವಿಶ್ಲೇಷಣೆ ಮತ್ತು ಶಿಫಾರಸುಗಳು"
    }
}

# ============================
# Data Classes
# ============================
@dataclass
class SectionInfo:
    section: str
    title: str
    provision: str
    punishment: Optional[str]
    cognizable: Optional[bool] = None
    bailable: Optional[bool] = None
    compoundable: Optional[bool] = None
    confidence: float = 0.0
    reasoning: Optional[str] = None

@dataclass
class AnalyzeResult:
    case_type: str
    law_domain: str
    applicable_sections: List[SectionInfo]
    evidence: List[str]
    actionable_steps: List[str]
    confidence: float
    generated_documents: Dict[str, str]
    detailed_analysis: str
    follow_up_questions: List[str]
    comprehensive_solution: str

# ============================
# Interactive Legal Model
# ============================
class InteractiveLegalModel:
    def __init__(self, ipc_metadata_path="ipc_metadata.json", gemini_model_name=MODEL_NAME):
        self.ipc = self._load_json(ipc_metadata_path)
        self.gemini_model_name = gemini_model_name
        self.llm = genai.GenerativeModel(model_name=self.gemini_model_name)

        # Enhanced case classification
        self.case_keyword_map = {
            "theft": ["steal", "stolen", "theft", "robbery", "burglary", "pickpocket", "loot"],
            "blackmail": ["blackmail", "extort", "threat", "demand money", "intimidate", "coerce"],
            "assault": ["assault", "hit", "beat", "injured", "attack", "violence", "harm"],
            "rape": ["rape", "sexual assault", "molest", "harassment", "abuse"],
            "fraud": ["fraud", "cheat", "scam", "forged", "fake", "deceive", "embezzle"],
            "cybercrime": ["online", "social media", "email", "phishing", "hack", "cyber", "internet"],
            "domestic": ["wife", "husband", "dowry", "domestic", "family", "marriage"],
            "defamation": ["defamation", "reputation", "slander", "libel", "false accusation"],
            "property": ["property", "land", "house", "real estate", "ownership", "title"],
            "contract": ["contract", "agreement", "breach", "business", "commercial"]
        }

    def _load_json(self, path: str) -> Dict[str, Any]:
        if not os.path.exists(path):
            return {}
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def classify_case_type(self, text: str):
        text_l = text.lower()
        for ctype, kws in self.case_keyword_map.items():
            if any(kw in text_l for kw in kws):
                return ctype
        return "general"

    def retrieve_sections(self, text: str, top_k: int = 5) -> List[SectionInfo]:
        text_l = text.lower()
        candidates = []
        for sec, meta in self.ipc.items():
            combined = (meta.get("title", "") + " " + meta.get("provision", "")).lower()
            overlap = sum(1 for tok in re.findall(r"\w+", text_l) if tok in combined)
            if overlap > 0:
                candidates.append(SectionInfo(
                    section=sec,
                    title=meta.get("title", ""),
                    provision=meta.get("provision", ""),
                    punishment=meta.get("punishment"),
                    cognizable=meta.get("cognizable"),
                    bailable=meta.get("bailable"),
                    compoundable=meta.get("compoundable"),
                    confidence=min(0.95, 0.3 + overlap/8)
                ))
        return sorted(candidates, key=lambda x: x.confidence, reverse=True)[:top_k]

    def generate_follow_up_questions(self, user_text: str, case_type: str, language: str) -> List[str]:
        """Generate follow-up questions to gather more information"""
        language_name = [k for k, v in SUPPORTED_LANGUAGES.items() if v == language][0]
        
        prompt = f"""
        Based on this {case_type} case description: {user_text}
        
        Generate 5-6 specific follow-up questions in {language_name} language to gather essential information for better legal analysis:
        - Focus on missing details that affect legal outcome
        - Ask about timeline, evidence, parties involved
        - Include questions about damages, witnesses, documentation
        - Make questions specific and actionable
        
        Format as numbered list in {language_name} language.
        """
        
        try:
            response = self.llm.generate_content(prompt)
            questions_text = response.text
            questions = [q.strip() for q in questions_text.split('\n') if q.strip() and any(char.isdigit() for char in q[:5])]
            return questions[:6] if questions else [f"Please provide more details about your case in {language_name}"]
        except Exception as e:
            return [f"Please provide more details about your case: {str(e)}"]

    def generate_comprehensive_solution(self, user_text: str, additional_info: str, case_type: str, language: str) -> str:
        """Generate comprehensive legal solution with all gathered information"""
        language_name = [k for k, v in SUPPORTED_LANGUAGES.items() if v == language][0]
        
        prompt = f"""
        As an expert Indian legal advisor, provide a comprehensive legal solution in {language_name} language:
        
        Original Case: {user_text}
        Additional Information: {additional_info}
        Case Type: {case_type}
        
        Provide detailed analysis covering:
        1. Complete legal assessment
        2. Strength and weaknesses of the case
        3. Multiple legal options and strategies
        4. Step-by-step action plan with timelines
        5. Potential outcomes and consequences
        6. Risk mitigation strategies
        7. Alternative dispute resolution options
        8. Cost implications and legal fee estimates
        
        Make it comprehensive and actionable in {language_name} language.
        """
        
        try:
            response = self.llm.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Comprehensive solution unavailable: {str(e)}"

    def generate_detailed_analysis(self, user_text: str, language: str) -> str:
        """Generate detailed legal analysis"""
        language_name = [k for k, v in SUPPORTED_LANGUAGES.items() if v == language][0]
        
        prompt = f"""
        As an expert Indian legal advisor, provide detailed case analysis in {language_name} language:
        
        Case: {user_text}
        
        Analyze:
        1. Legal implications and complexity
        2. Applicable laws and regulations
        3. Potential legal challenges
        4. Success probability assessment
        5. Required evidence and documentation
        
        Respond entirely in {language_name} language.
        """
        
        try:
            response = self.llm.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Analysis unavailable: {str(e)}"

    def generate_reasoning(self, user_text: str, sections: List[SectionInfo], language: str) -> List[SectionInfo]:
        """Generate reasoning for each section"""
        language_name = [k for k, v in SUPPORTED_LANGUAGES.items() if v == language][0]
        
        for s in sections:
            try:
                prompt = f"""
                Explain in {language_name} why IPC Section {s.section} ({s.title}) applies:
                Case: {user_text}
                
                Provide clear reasoning in {language_name} language.
                """
                resp = self.llm.generate_content(prompt)
                s.reasoning = resp.text
            except Exception as e:
                s.reasoning = f"Reasoning unavailable: {e}"
        return sections

    def evidence_suggestions(self, case_type: str, user_text: str, language: str) -> List[str]:
        """Generate evidence suggestions"""
        language_name = [k for k, v in SUPPORTED_LANGUAGES.items() if v == language][0]
        
        prompt = f"""
        For this {case_type} case: {user_text}
        
        Suggest specific evidence in {language_name} language:
        - Physical evidence
        - Digital evidence  
        - Documentation
        - Witness information
        
        Provide 6-7 specific suggestions in {language_name}.
        """
        
        try:
            response = self.llm.generate_content(prompt)
            evidence_list = [item.strip() for item in response.text.split('\n') if item.strip() and not item.strip().startswith('#')]
            return evidence_list[:7] if evidence_list else [f"Evidence suggestions unavailable in {language_name}"]
        except Exception as e:
            return [f"Evidence unavailable: {str(e)}"]

    def generate_action_steps(self, user_text: str, case_type: str, language: str) -> List[str]:
        """Generate action steps"""
        language_name = [k for k, v in SUPPORTED_LANGUAGES.items() if v == language][0]
        
        prompt = f"""
        For this {case_type} case: {user_text}
        
        Provide action plan in {language_name} language:
        - Immediate actions (0-7 days)
        - Short-term (1-4 weeks)
        - Legal proceedings
        - Precautions
        
        Give 6-8 prioritized steps in {language_name}.
        """
        
        try:
            response = self.llm.generate_content(prompt)
            actions_list = [item.strip() for item in response.text.split('\n') if item.strip() and not item.strip().startswith('#')]
            return actions_list[:8] if actions_list else [f"Action steps unavailable in {language_name}"]
        except Exception as e:
            return [f"Actions unavailable: {str(e)}"]

    def generate_document(self, doc_type: str, user_text: str, sections: List[SectionInfo], language: str) -> str:
        """Generate legal documents"""
        language_name = [k for k, v in SUPPORTED_LANGUAGES.items() if v == language][0]
        
        prompt = f"""
        Draft {doc_type} in {language_name} language:
        Case: {user_text}
        Sections: {[f"{s.section} - {s.title}" for s in sections]}
        
        Include proper format and terminology in {language_name}.
        """
        
        try:
            response = self.llm.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"{doc_type} unavailable: {str(e)}"

    def analyze_query(self, user_text: str, language: str = "en", additional_info: str = ""):
        """Complete analysis with interactive features"""
        case_type = self.classify_case_type(user_text)
        sections = self.retrieve_sections(user_text)
        sections = self.generate_reasoning(user_text, sections, language)
        evidence = self.evidence_suggestions(case_type, user_text, language)
        action_steps = self.generate_action_steps(user_text, case_type, language)
        detailed_analysis = self.generate_detailed_analysis(user_text, language)
        follow_up_questions = self.generate_follow_up_questions(user_text, case_type, language)
        
        # Generate comprehensive solution if additional info provided
        comprehensive_solution = ""
        if additional_info.strip():
            comprehensive_solution = self.generate_comprehensive_solution(user_text, additional_info, case_type, language)
        
        docs = {
            "FIR": self.generate_document("FIR", user_text, sections, language),
            "Complaint": self.generate_document("Legal Complaint", user_text, sections, language)
        }
        
        return AnalyzeResult(
            case_type=case_type,
            law_domain="Criminal/Civil",
            applicable_sections=sections,
            evidence=evidence,
            actionable_steps=action_steps,
            confidence=0.87,
            generated_documents=docs,
            detailed_analysis=detailed_analysis,
            follow_up_questions=follow_up_questions,
            comprehensive_solution=comprehensive_solution
        )

# ============================
# Streamlit UI Setup
# ============================
st.set_page_config(
    page_title="Interactive Indian Legal Advisor",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "selected_language" not in st.session_state:
    st.session_state.selected_language = "English"
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "gathering_info" not in st.session_state:
    st.session_state.gathering_info = False
if "current_case" not in st.session_state:
    st.session_state.current_case = ""
if "additional_info" not in st.session_state:
    st.session_state.additional_info = ""
if "legal_model" not in st.session_state:
    # Initialize IPC metadata
    enhanced_ipc = {
        "379": {"title": "Theft", "provision": "Whoever intends to take dishonestly any movable property out of the possession of any person without that person's consent", "punishment": "Imprisonment up to 3 years or fine or both", "cognizable": True, "bailable": True, "compoundable": False},
        "420": {"title": "Cheating and dishonestly inducing delivery of property", "provision": "Whoever cheats and thereby dishonestly induces the person deceived to deliver any property", "punishment": "Imprisonment up to 7 years and fine", "cognizable": True, "bailable": True, "compoundable": False},
        "384": {"title": "Punishment for extortion", "provision": "Whoever commits extortion shall be punished with imprisonment", "punishment": "Imprisonment up to 3 years or fine or both", "cognizable": True, "bailable": True, "compoundable": False},
        "375": {"title": "Rape", "provision": "A man is said to commit rape if he has sexual intercourse with a woman under circumstances falling under any of the six following descriptions", "punishment": "Rigorous imprisonment for not less than 10 years", "cognizable": True, "bailable": False, "compoundable": False},
        "498A": {"title": "Husband or relative of husband of a woman subjecting her to cruelty", "provision": "Whoever, being the husband or the relative of the husband of a woman, subjects such woman to cruelty", "punishment": "Imprisonment up to 3 years and fine", "cognizable": True, "bailable": False, "compoundable": False},
        "506": {"title": "Punishment for criminal intimidation", "provision": "Whoever commits the offence of criminal intimidation shall be punished", "punishment": "Imprisonment up to 2 years or fine or both", "cognizable": True, "bailable": True, "compoundable": True},
        "323": {"title": "Punishment for voluntarily causing hurt", "provision": "Whoever voluntarily causes hurt shall be punished", "punishment": "Imprisonment up to 1 year or fine up to 1000 or both", "cognizable": True, "bailable": True, "compoundable": True},
        "354": {"title": "Assault or criminal force to woman with intent to outrage her modesty", "provision": "Whoever assaults or uses criminal force to any woman", "punishment": "Imprisonment up to 5 years and fine", "cognizable": True, "bailable": False, "compoundable": False}
    }
    
    if not os.path.exists("ipc_metadata.json"):
        with open("ipc_metadata.json", "w", encoding="utf-8") as f:
            json.dump(enhanced_ipc, f, indent=2, ensure_ascii=False)
    
    st.session_state.legal_model = InteractiveLegalModel("ipc_metadata.json", MODEL_NAME)

# Language Selection in Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    selected_language = st.selectbox(
        UI_TEXT[st.session_state.selected_language]["language_select"],
        options=list(SUPPORTED_LANGUAGES.keys()),
        index=list(SUPPORTED_LANGUAGES.keys()).index(st.session_state.selected_language)
    )
    
    if selected_language != st.session_state.selected_language:
        st.session_state.selected_language = selected_language
        st.rerun()
    
    st.markdown("---")
    st.markdown("### 📞 Emergency Numbers")
    st.markdown("**Police:** 100")
    st.markdown("**Women Helpline:** 1091")
    st.markdown("**Legal Aid:** 15100")
    st.markdown("**Child Helpline:** 1098")
    st.markdown("**Senior Citizen Helpline:** 14567")
    
    st.markdown("---")
    if st.button(UI_TEXT[selected_language]["clear_chat"]):
        st.session_state.chat_history = []
        st.session_state.gathering_info = False
        st.session_state.current_case = ""
        st.session_state.additional_info = ""
        st.rerun()
    
    # Case Progress Indicator
    if st.session_state.gathering_info:
        st.markdown("---")
        st.markdown("### 📋 Case Progress")
        st.progress(0.5, "Gathering information...")

# Get current language text
current_text = UI_TEXT[selected_language]
language_code = SUPPORTED_LANGUAGES[selected_language]

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1.5rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 15px;
        border-radius: 15px 15px 5px 15px;
        margin: 10px 0;
        margin-left: 20%;
        box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        animation: slideInRight 0.3s ease-out;
    }
    
    .assistant-message {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 15px;
        border-radius: 15px 15px 15px 5px;
        margin: 10px 0;
        margin-right: 20%;
        box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        animation: slideInLeft 0.3s ease-out;
    }
    
    .follow-up-message {
        background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
        color: #333;
        padding: 15px;
        border-radius: 15px;
        margin: 10px 0;
        margin-right: 20%;
        box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        border-left: 5px solid #ff6b6b;
    }
    
    .solution-message {
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        color: #333;
        padding: 20px;
        border-radius: 15px;
        margin: 10px 0;
        box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        border-left: 5px solid #00d2ff;
    }
    
    .section-card {
        background: #f8f9fa;
        border: 1px solid #e9ecef;
        border-left: 4px solid #007bff;
        padding: 15px;
        margin: 10px 0;
        border-radius: 8px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
    
    .evidence-item {
        background: #e8f5e8;
        padding: 12px;
        margin: 8px 0;
        border-radius: 8px;
        border-left: 4px solid #28a745;
        transition: all 0.3s ease;
    }
    
    .evidence-item:hover {
        transform: translateX(5px);
        box-shadow: 0 3px 8px rgba(0,0,0,0.1);
    }
    
    .action-item {
        background: #fff3cd;
        padding: 12px;
        margin: 8px 0;
        border-radius: 8px;
        border-left: 4px solid #ffc107;
        transition: all 0.3s ease;
    }
    
    .action-item:hover {
        transform: translateX(5px);
        box-shadow: 0 3px 8px rgba(0,0,0,0.1);
    }
    
    .question-item {
        background: #e1f5fe;
        padding: 12px;
        margin: 8px 0;
        border-radius: 8px;
        border-left: 4px solid #03a9f4;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .question-item:hover {
        background: #b3e5fc;
        transform: translateX(5px);
    }
    
    .disclaimer {
        background: #f8d7da;
        color: #721c24;
        padding: 15px;
        border-radius: 8px;
        margin: 20px 0;
        border: 1px solid #f5c6cb;
    }
    
    .progress-indicator {
        background: #e3f2fd;
        padding: 15px;
        border-radius: 8px;
        margin: 15px 0;
        border-left: 4px solid #2196f3;
    }
    
    @keyframes slideInRight {
        from { opacity: 0; transform: translateX(100px); }
        to { opacity: 1; transform: translateX(0); }
    }
    
    @keyframes slideInLeft {
        from { opacity: 0; transform: translateX(-100px); }
        to { opacity: 1; transform: translateX(0); }
    }
    
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        border-radius: 8px;
        color: white;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
</style>
""", unsafe_allow_html=True)

# Main Header
st.markdown(f"""
<div class="main-header">
    <h1>{current_text['title']}</h1>
    <p>{current_text['subtitle']}</p>
    <small>AI-Powered Interactive Legal Assistant | Gemini 1.5 Flash</small>
</div>
""", unsafe_allow_html=True)

# Chat Interface
st.subheader(f"💬 Interactive Legal Consultation ({selected_language})")

# Display chat history
chat_container = st.container()
with chat_container:
    for i, entry in enumerate(st.session_state.chat_history):
        if len(entry) == 3:  # Standard message format
            role, message, analysis = entry
            
            if role == "user":
                st.markdown(f'<div class="user-message"><strong>You:</strong><br>{message}</div>', unsafe_allow_html=True)
            elif role == "assistant":
                st.markdown(f'<div class="assistant-message"><strong>Legal Advisor:</strong><br>{message}</div>', unsafe_allow_html=True)
            elif role == "follow_up":
                st.markdown(f'<div class="follow-up-message"><strong>Legal Advisor:</strong><br>{message}</div>', unsafe_allow_html=True)
            elif role == "solution":
                st.markdown(f'<div class="solution-message"><strong>Final Legal Solution:</strong><br>{message}</div>', unsafe_allow_html=True)
            
            # Display detailed analysis if available (fixed nested expander issue)
            if analysis and role != "follow_up":
                st.markdown("---")
                
                # Case Classification
                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"**{current_text['case_type']}** {analysis.case_type.title()}")
                with col2:
                    st.success(f"**{current_text['confidence']}** {analysis.confidence:.0%}")
                
                # Detailed Analysis
                if analysis.detailed_analysis:
                    st.markdown(f"### 🔍 {current_text['legal_reasoning']}")
                    st.markdown(analysis.detailed_analysis)
                
                # Applicable Sections (using columns instead of nested expanders)
                if analysis.applicable_sections:
                    st.markdown(f"### {current_text['applicable_sections']}")
                    for section in analysis.applicable_sections:
                        st.markdown(f'<div class="section-card">', unsafe_allow_html=True)
                        st.markdown(f"**📜 Section {section.section}: {section.title}**")
                        st.markdown(f"**Provision:** {section.provision}")
                        if section.punishment:
                            st.markdown(f"**{current_text['punishment_details']}** {section.punishment}")
                        if section.reasoning:
                            st.markdown(f"**{current_text['legal_reasoning']}**")
                            st.markdown(section.reasoning)
                        
                        # Legal attributes in columns
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            cognizable_text = "✅ Cognizable" if section.cognizable else "❌ Non-Cognizable"
                            st.markdown(cognizable_text)
                        with col2:
                            bailable_text = "✅ Bailable" if section.bailable else "❌ Non-Bailable"
                            st.markdown(bailable_text)
                        with col3:
                            compoundable_text = "✅ Compoundable" if section.compoundable else "❌ Non-Compoundable"
                            st.markdown(compoundable_text)
                        st.markdown('</div>', unsafe_allow_html=True)
                
                # Evidence Suggestions
                if analysis.evidence:
                    st.markdown(f"### {current_text['evidence_suggestions']}")
                    for evidence in analysis.evidence:
                        st.markdown(f'<div class="evidence-item">📋 {evidence}</div>', unsafe_allow_html=True)
                
                # Action Steps
                if analysis.actionable_steps:
                    st.markdown(f"### {current_text['next_steps']}")
                    for idx, step in enumerate(analysis.actionable_steps, 1):
                        st.markdown(f'<div class="action-item">{idx}. {step}</div>', unsafe_allow_html=True)
                
                # Follow-up Questions
                if analysis.follow_up_questions and not analysis.comprehensive_solution:
                    st.markdown(f"### ❓ {current_text['follow_up']}")
                    for question in analysis.follow_up_questions:
                        st.markdown(f'<div class="question-item">❓ {question}</div>', unsafe_allow_html=True)
                
                # Comprehensive Solution
                if analysis.comprehensive_solution:
                    st.markdown(f"### {current_text['final_analysis']}")
                    st.markdown(analysis.comprehensive_solution)
                
                # Generated Documents
                if analysis.generated_documents:
                    st.markdown(f"### {current_text['document_draft']}")
                    doc_tab1, doc_tab2 = st.tabs(["📄 FIR Draft", "📄 Complaint Draft"])
                    
                    with doc_tab1:
                        st.text_area("FIR Content", analysis.generated_documents.get("FIR", ""), height=200, key=f"fir_{i}")
                        st.download_button(
                            label="Download FIR",
                            data=analysis.generated_documents.get("FIR", ""),
                            file_name=f"FIR_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                            mime="text/plain",
                            key=f"download_fir_{i}"
                        )
                    
                    with doc_tab2:
                        st.text_area("Complaint Content", analysis.generated_documents.get("Complaint", ""), height=200, key=f"complaint_{i}")
                        st.download_button(
                            label="Download Complaint",
                            data=analysis.generated_documents.get("Complaint", ""),
                            file_name=f"Complaint_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                            mime="text/plain",
                            key=f"download_complaint_{i}"
                        )

# Input Section
st.markdown("---")

# Show different input based on current state
if st.session_state.gathering_info:
    st.markdown(f'<div class="progress-indicator">📝 Gathering additional information for: <strong>{st.session_state.current_case[:100]}...</strong></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([4, 1])
    with col1:
        additional_input = st.text_area(
            "Please provide additional details based on the questions above:",
            placeholder="Answer the follow-up questions with specific details...",
            height=120,
            key="additional_input"
        )
    
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        generate_solution = st.button(
            f"🎯 {current_text['generating_solution']}",
            type="primary",
            use_container_width=True
        )
    
    if generate_solution and additional_input.strip():
        st.session_state.additional_info = additional_input.strip()
        
        with st.spinner(current_text["generating_solution"]):
            try:
                # Generate comprehensive solution
                final_analysis = st.session_state.legal_model.analyze_query(
                    st.session_state.current_case,
                    language_code,
                    st.session_state.additional_info
                )
                
                solution_message = f"""
                {current_text['final_analysis']}
                
                Based on your initial case and additional information provided, here's your comprehensive legal solution with detailed analysis, multiple options, and complete action plan.
                """
                
                # Add to chat history
                st.session_state.chat_history.append(("user", additional_input.strip(), None))
                st.session_state.chat_history.append(("solution", solution_message, final_analysis))
                
                # Reset gathering state
                st.session_state.gathering_info = False
                st.session_state.current_case = ""
                st.session_state.additional_info = ""
                
            except Exception as e:
                error_message = f"Error generating comprehensive solution: {str(e)}"
                st.session_state.chat_history.append(("assistant", error_message, None))
        
        st.rerun()

else:
    # Normal input mode
    col1, col2 = st.columns([4, 1])
    
    with col1:
        user_query = st.text_area(
            current_text["query_label"],
            placeholder=current_text["query_placeholder"],
            height=100,
            key="user_input"
        )
    
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        send_button = st.button(
            f"📤 {current_text['send']}", 
            type="primary",
            use_container_width=True
        )
    
    # Process user input
    if send_button and user_query.strip():
        # Add user message to history
        st.session_state.chat_history.append(("user", user_query.strip(), None))
        
        # Show processing message
        with st.spinner(current_text["analyzing"]):
            try:
                # Analyze the query
                analysis_result = st.session_state.legal_model.analyze_query(
                    user_query.strip(), 
                    language_code
                )
                
                # Generate initial response message
                response_message = f"""
                {current_text['case_analysis']} **{analysis_result.case_type.title()}**
                
                📋 **{len(analysis_result.applicable_sections)}** applicable legal sections identified
                🎯 **{len(analysis_result.evidence)}** evidence items suggested  
                📝 **{len(analysis_result.actionable_steps)}** action steps recommended
                
                Review the detailed analysis below. I'll ask follow-up questions to provide you with a comprehensive legal solution.
                """
                
                # Add assistant response to history
                st.session_state.chat_history.append(("assistant", response_message, analysis_result))
                
                # Generate follow-up questions
                if analysis_result.follow_up_questions:
                    follow_up_message = f"""
                    {current_text['follow_up']}
                    
                    Please provide specific answers to help me give you the best legal guidance and solution.
                    """
                    
                    st.session_state.chat_history.append(("follow_up", follow_up_message, analysis_result))
                    st.session_state.gathering_info = True
                    st.session_state.current_case = user_query.strip()
                
            except Exception as e:
                error_message = f"I apologize, but I encountered an error while analyzing your case. Please check your API key configuration and try again. Error: {str(e)}"
                st.session_state.chat_history.append(("assistant", error_message, None))
        
        # Clear input and refresh
        st.rerun()

# Quick Help Section
with st.expander("❓ How to use this Interactive Legal Advisor", expanded=False):
    if selected_language == "English":
        st.markdown("""
        ### 🚀 Getting Started:
        1. **Select your preferred language** from the sidebar
        2. **Describe your legal issue** in detail in the text box
        3. **Click Send** to get initial legal analysis
        4. **Answer follow-up questions** for comprehensive guidance
        5. **Receive detailed legal solution** with multiple options
        6. **Download legal documents** if needed
        
        ### 💡 Interactive Process:
        - **Initial Analysis**: Get immediate legal assessment
        - **Follow-up Questions**: Provide specific details for better guidance
        - **Comprehensive Solution**: Receive complete legal strategy with multiple options
        - **Document Generation**: Get properly formatted legal documents
        
        ### 🎯 What makes this different:
        - **Interactive questioning** to gather complete information
        - **Multiple legal strategies** and options
        - **Step-by-step action plans** with timelines
        - **Risk assessment** and mitigation strategies
        - **Alternative dispute resolution** options
        - **Cost implications** and fee estimates
        
        ### 🔒 Privacy & Security:
        - Your conversations are not stored permanently
        - Avoid sharing sensitive personal information
        - This tool provides guidance, not official legal advice
        """)
    elif selected_language == "Telugu":
        st.markdown("""
        ### 🚀 మొదలుపెట్టడం:
        1. **మీ ఇష్ట భాష** సైడ్‌బార్ నుండి ఎంచుకోండి
        2. **మీ న్యాయ సమస్యను** వివరంగా వర్ణించండి
        3. **పంపు బటన్** క్లిక్ చేసి ప్రాథమిక న్యాయ విశ్లేషణ పొందండి
        4. **ఫాలో-అప్ ప్రశ్నలకు** సమాధానం ఇవ్వండి
        5. **వివరణాత్మక న్యాయ పరిష్కారం** పొందండి
        6. **అవసరమైతే న్యాయ పత్రాలను** డౌన్‌లోడ్ చేసుకోండి
        
        ### 💡 ఇంటరాక్టివ్ ప్రక్రియ:
        - **ప్రాథమిక విశ్లేషణ**: తక్షణ న్యాయ అంచనా
        - **ఫాలో-అప్ ప్రశ్నలు**: మెరుగైన మార్గదర్శనం కోసం వివరాలు
        - **సమగ్ర పరిష్కారం**: పూర్తి న్యాయ వ్యూహంతో అనేక ఎంపికలు
        - **పత్రాల తయారీ**: సరైన ఫార్మాట్‌లో న్యాయ పత్రాలు
        """)

# Disclaimer
st.markdown("---")
st.markdown(f'<div class="disclaimer">⚠️ <strong>Important:</strong> {current_text["disclaimer"]}</div>', unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <p>🏛️ <strong>Interactive Indian Legal Advisor</strong> | Powered by AI & Gemini 1.5 Flash</p>
    <p>📞 Emergency: Police (100) | Women Helpline (1091) | Legal Aid (15100) | Child Helpline (1098)</p>
    <p><small>This interactive tool gathers detailed information to provide comprehensive legal guidance. Always consult a qualified attorney for official legal advice.</small></p>
</div>
""", unsafe_allow_html=True)