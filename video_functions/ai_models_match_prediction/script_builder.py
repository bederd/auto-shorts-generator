from typing import Dict, Any, List
from core.models.sports_match_packet import SportsMatchPacket
from core.models.ai_model_prediction_packet import AIModelPredictionPacket

class ScriptBuilder:
    @staticmethod
    def build(packet: SportsMatchPacket, ai_packets: List[AIModelPredictionPacket], language: str = "tr") -> Dict[str, Any]:
        team_a = packet.team_a or "Team A"
        team_b = packet.team_b or "Team B"
        
        eng = language != "tr"
        intro = f"Huge match: {team_a} vs {team_b}. We asked the AI." if eng else f"Dev maç yaklaşıyor: {team_a} - {team_b}. Yapay zekalara sorduk."
        outro = "Who wins? Comment below." if eng else "Peki sence kim kazanacak? Yorumlara yaz."
        
        segments = [{"type": "intro", "text": intro}]
        for p in ai_packets:
            txt = f"{p.label} predicts: {p.score_guess}. {p.rationale_line}" if eng else f"{p.label} tahmini: Maç {p.score_guess} biter. {p.rationale_line}"
            segments.append({"type": "prediction_block", "model": p.label, "text": txt})
            
        segments.append({"type": "outro_cta", "text": outro})
        return {"intro_hook": intro, "outro_cta": outro, "segments": segments}
