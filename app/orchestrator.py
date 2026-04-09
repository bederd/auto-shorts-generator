import uuid
from datetime import datetime, timezone
from core.utils.logger import get_logger
from app.config import MasterConfig

# Ingestion
from ingestion.trends.provider_factory import get_trend_provider
from ingestion.storage.raw_trends_store import RawTrendsStore
from ingestion.storage.normalized_trends_store import NormalizedTrendsStore
from ingestion.storage.selected_trends_store import SelectedTrendsStore\nfrom ingestion.storage.sports_match_packets_store import SportsMatchPacketsStore\nfrom ingestion.storage.video_function_packages_store import VideoFunctionPackagesStore\nfrom video_functions.ai_models_match_prediction.package_builder import PackageBuilder as AIVideoPackageBuilder\nfrom sports.match_packet_builder import MatchPacketBuilder
from ingestion.trends.normalizer import TrendNormalizer
from core.contracts.trend_provider import TrendProvider

# Routing
from routing.router_agent import RouterAgent
from routing.duplicate_filter import DuplicateFilter
from routing.trend_ranker import TrendRanker
from routing.selection_policy import SelectionPolicy

logger = get_logger(__name__)

class PipelineOrchestrator:
    """Coordinates the autonomous short-video media pipeline stages."""
    
    def __init__(self, config: MasterConfig):
        self.config = config
        self.trend_provider: TrendProvider = get_trend_provider(self.config)
        
        # Stores
        self.raw_store = RawTrendsStore(self.config.storage)
        self.normalized_store = NormalizedTrendsStore(self.config.storage)
        self.selected_store = SelectedTrendsStore(self.config.storage)\n        self.sports_packets_store = SportsMatchPacketsStore(self.config.storage)\n        self.video_packages_store = VideoFunctionPackagesStore(self.config.storage)
        
        # Modules
        self.normalizer = TrendNormalizer()
        self.router = RouterAgent(use_llm=self.config.pipeline.enable_prompt_agents)
        
        logger.info(f"PipelineOrchestrator initialized in {self.config.app.environment} mode.")
        
    def generate_run_id(self) -> str:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        short_uuid = str(uuid.uuid4())[:8]
        return f"run_{timestamp}_{short_uuid}"
        
    def collect_trends(self, run_id: str) -> list:
        logger.info(f"[{run_id}] Stage 1: Collecting trends...")
        provider_name = self.config.pipeline.trend_provider
        try:
            raw_trends = self.trend_provider.fetch_raw_trends(limit=50) # fetch wider pool initially
        except Exception as e:
            logger.error(f"[{run_id}] Critical failure during trend collection: {e}")
            raise

        if raw_trends:
            self.raw_store.save(raw_trends, run_id, prefix=f"{provider_name}_raw")
            logger.info(f"[{run_id}] Collection succeeded. {len(raw_trends)} raw rows collected.")
        else:
            logger.warning(f"[{run_id}] Collection succeeded but zero raw rows were found.")
            
        return raw_trends
        
    def normalize_trends(self, raw_trends: list, run_id: str) -> list:
        logger.info(f"[{run_id}] Stage 2: Normalizing trends...")
        if not raw_trends: return []
        normalized = self.normalizer.normalize_list(raw_trends, run_id)
        if normalized:
            self.normalized_store.save(normalized, run_id)
            logger.info(f"[{run_id}] Normalization succeeded. {len(normalized)} items mapped.")
        return normalized
        
    def select_trends(self, normalized_trends: list, run_id: str) -> list:
        logger.info(f"[{run_id}] Stage 3: Routing & Selecting trends for research...")
        if not normalized_trends: return []
        
        # A) Filter duplicates
        unique_trends = DuplicateFilter.filter_trends(normalized_trends)
        
        # B) Classify topics
        classified_trends = self.router.classify(unique_trends)
        
        # C) Rank trends
        ranked_trends = TrendRanker.rank(classified_trends)
        
        # D) Apply Selection Policy
        selected = SelectionPolicy.select(
            ranked_trends=ranked_trends,
            max_selected=self.config.pipeline.max_selected_trends,
            min_score=0.5
        )
        
        if selected:
            self.selected_store.save(selected, run_id)
            
        logger.info(f"[{run_id}] Routing completed. {len(normalized_trends)} normalized -> {len(selected)} selected.")
        return selected

    
    def build_sports_match_packets(self, selected_trends: list, run_id: str) -> list:
        logger.info(f"[{run_id}] Stage 4a: Building sports match analysis packets...")
        if not selected_trends: return []
        
        packets = []
        for trend in selected_trends:
            packet = MatchPacketBuilder.build(trend, run_id)
            if packet:
                packets.append(packet)
                
        if packets:
            self.sports_packets_store.save(packets, run_id)
            logger.info(f"[{run_id}] Sports match packets generated: {len(packets)}")
        else:
            logger.info(f"[{run_id}] No qualifying sports matches detected among selected.")
            
        return packets\n\n    
    def build_video_function_packages(self, sports_packets: list, run_id: str) -> list:
        logger.info(f"[{run_id}] Stage 4b: Building video function packages...")
        if not sports_packets: return []
        
        video_packages = []
        for packet in sports_packets:
            vfp = AIVideoPackageBuilder.build(packet, run_id)
            if vfp: video_packages.append(vfp)
                
        if video_packages:
            self.video_packages_store.save(video_packages, run_id)
            logger.info(f"[{run_id}] Video function packages generated: {len(video_packages)}")
        else:
            logger.info(f"[{run_id}] No qualifying packets for AI Match Prediction v1.")
            
        return video_packages\n\n    def verify_trends(self, selected_trends: list, run_id: str) -> list:
        logger.info(f"[{run_id}] Stage 4: Verifying trends and gathering facts... (Safety Placeholder)")
        return []
        
    def build_packets(self, verified_bundles: list, run_id: str) -> list:
        logger.info(f"[{run_id}] Stage 5: Building content packets... (Safety Placeholder)")
        return []
        
    def prepare_render_jobs(self, content_packets: list, run_id: str) -> list:
        logger.info(f"[{run_id}] Stage 6: Preparing render jobs... (Safety Placeholder)")
        return []
        
    def run(self) -> None:
        run_id = self.generate_run_id()
        logger.info(f"--- Pipeline Run Started [ID: {run_id}] ---")
        try:
            raw = self.collect_trends(run_id)
            normalized = self.normalize_trends(raw, run_id)
            selected = self.select_trends(normalized, run_id)\n            sports_packets = self.build_sports_match_packets(selected, run_id)\n            video_packages = self.build_video_function_packages(sports_packets, run_id)
            bundles = self.verify_trends(selected, run_id)
            packets = self.build_packets(bundles, run_id)
            jobs = self.prepare_render_jobs(packets, run_id)
            logger.info(f"--- Pipeline Run Completed [ID: {run_id}]. Prepared {len(jobs)} jobs. ---")
        except NotImplementedError as e:
            logger.warning(f"Pipeline partially executed. Halted safely: {e}")
        except Exception as e:
            logger.error(f"Pipeline run {run_id} failed abruptly: {e}")
            raise
