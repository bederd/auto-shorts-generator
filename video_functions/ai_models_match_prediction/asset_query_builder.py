from typing import Dict, Any, List, Optional

class AssetQueryBuilder:
    """
    Generates a rich, grouped dictionary of search query candidates covering
    12+ intent buckets for both teams.  Supports image search, video search,
    and news/archive footage retrieval.  Target: 20+ candidates per match.
    """

    @staticmethod
    def build(packet, language: str = "tr") -> Dict[str, Any]:
        ta   = packet.team_a or "Team A"
        tb   = packet.team_b or "Team B"
        is_tr = (language == "tr")

        def t_queries(team: str) -> Dict[str, List[str]]:
            if is_tr:
                return {
                    "celebration":   [f"{team} gol sevinci", f"{team} şampiyonluk kutlaması", f"{team} zafer anı"],
                    "pressure":      [f"{team} hayal kırıklığı", f"{team} ağlayan taraftar", f"{team} baskı altında"],
                    "training":      [f"{team} antrenman idman", f"{team} top başı çalışma", f"{team} taktik hazırlık"],
                    "stadium":       [f"{team} stadyum boş saha", f"{team} dolu tribün atmosfer", f"{team} ev sahası gece"],
                    "fans":          [f"{team} taraftar koreografi", f"{team} tribün coşkusu", f"{team} taraftar kalabalığı"],
                    "coach":         [f"{team} teknik direktör taktik tahtası", f"{team} hoca maç kenarı"],
                    "player_hero":   [f"{team} yıldız oyuncu gol", f"{team} anahtar isim yakın plan"],
                    "pre_match":     [f"{team} ısınma", f"{team} soyunma odası çıkış tüneli"],
                }
            else:
                return {
                    "celebration":   [f"{team} goal celebration", f"{team} championship crowd", f"{team} victory scene"],
                    "pressure":      [f"{team} disappointed players", f"{team} crying fans", f"{team} under pressure"],
                    "training":      [f"{team} training session drills", f"{team} warm up", f"{team} tactical preparation"],
                    "stadium":       [f"{team} stadium empty aerial", f"{team} stadium full crowd night", f"{team} home ground"],
                    "fans":          [f"{team} fans supporter crowd", f"{team} tifo ultra chant", f"{team} fan culture"],
                    "coach":         [f"{team} manager touchline", f"{team} head coach tactical board"],
                    "player_hero":   [f"{team} star player closeup", f"{team} key player goal"],
                    "pre_match":     [f"{team} warm up pitch", f"{team} tunnel walk out"],
                }

        rivalry_q = (
            [f"{ta} {tb} tarihi karşılaşmalar", f"{ta} {tb} derbisi özet", f"{ta} vs {tb} dramatik gol", f"{ta} {tb} önceki maç şiddet"]
            if is_tr else
            [f"{ta} {tb} historic match", f"{ta} {tb} rivalry highlights", f"{ta} vs {tb} dramatic moment", f"{ta} {tb} previous encounter"]
        )

        crowd_q = (
            ["futbol tribün atmosferi sinematik", "stadyum ışıkları açılış", "taraftar piromanya dumanı", "büyük maç öncesi tünel gerilimi"]
            if is_tr else
            ["football stadium crowd cinematic", "stadium lights opening ceremony", "ultras tifo smoke flare", "big match pre-game tunnel tension"]
        )

        a_queries = t_queries(ta)
        b_queries = t_queries(tb)
        count = sum(len(v) for v in a_queries.values()) + sum(len(v) for v in b_queries.values()) + len(rivalry_q) + len(crowd_q)

        return {
            "team_a": a_queries,
            "team_b": b_queries,
            "rivalry": rivalry_q,
            "crowd_and_atmosphere": crowd_q,
            "meta": {
                "language":              language,
                "teams":                 [ta, tb],
                "query_count_estimate":  count,
                "intended_sources":      ["image_search", "video_search", "news_archive", "sports_media_clips"],
            }
        }
