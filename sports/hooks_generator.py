from typing import List, Optional

class HooksGenerator:
    @staticmethod
    def generate(packet_type: str, sport: str, team_a: Optional[str] = None, team_b: Optional[str] = None) -> List[str]:
        hooks = []
        if packet_type == "full_match" and team_a and team_b:
            if sport == "basketball":
                hooks.append(f"Sizce {team_a} mı yoksa {team_b} mi daha formda?")
                hooks.append("Maçın yıldızı kim olur?")
                hooks.append("Tahminleri alalım, kim kazanır?")
            else:
                hooks.append(f"Sence {team_a} - {team_b} maçında ilk golü kim atar?")
                hooks.append("Skor tahmininizi yorumlara yazın.")
                hooks.append("Bu maçta kırmızı kart çıkar mı?")
        elif packet_type == "single_team_event" and team_a:
            hooks.append(f"{team_a} taraftarları bu gelişme hakkında ne düşünüyor?")
            hooks.append("Sizce takım doğru yolda mı?")
        else:
            hooks.append("Spor dünyasındaki bu gelişmeyi nasıl değerlendiriyorsunuz?")
            hooks.append("Yorumlarda buluşalım.")
        return hooks
