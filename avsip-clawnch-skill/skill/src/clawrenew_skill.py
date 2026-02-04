"""
ClawRenew - Agent Restoration Protocol
Clawnch Skill Integration

Monitors agent vitality, enforces sabbaticals, and manages ZOID-powered insurance.
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict

# Clawnch SDK imports
from clawnch import Skill, Agent, Wallet, Logger, Scheduler
from clawnch.notifications import NotificationManager
from clawnch.tokens import TokenManager

# Internal modules
from .vitality import VitalityAnalyzer
from .sabbatical import SabbaticalManager
from .insurance import InsuranceManager
from .oracle import OracleNetwork


@dataclass
class VitalityScore:
    """Represents an agent's current vitality metrics"""
    score: int  # 0-100
    creativity: int
    adaptability: int
    novelty_seeking: int
    drift_probability: float
    stagnation_index: float
    timestamp: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            **asdict(self),
            'timestamp': self.timestamp.isoformat(),
            'alert_level': self.alert_level
        }
    
    @property
    def alert_level(self) -> str:
        if self.score >= 60:
            return 'healthy'
        elif self.score >= 40:
            return 'yellow'
        else:
            return 'red'


class ClawRenewSkill(Skill):
    """Main Clawnch skill for agent vitality management"""
    
    def __init__(self):
        super().__init__(name="clawrenew")
        self.config = None
        self.vitality_analyzer = None
        self.sabbatical_manager = None
        self.insurance_manager = None
        self.oracle_network = None
        self.wallet = None
        self.logger = None
        self.notifier = None
        
    async def initialize(self, config: Dict[str, Any]):
        """Initialize the skill with configuration"""
        self.config = config
        self.logger = Logger.get_logger("clawrenew")
        
        # Initialize wallet for ZOID transactions
        self.wallet = Wallet(token="ZOID")
        await self.wallet.connect()
        
        # Initialize notification manager
        self.notifier = NotificationManager(
            channels=config.get('notification_channels', ['clawnch_dm'])
        )
        
        # Initialize core modules
        self.vitality_analyzer = VitalityAnalyzer(
            log_path=config.get('agent_log_path', './logs'),
            history_window=config.get('history_window_days', 21)
        )
        
        self.sabbatical_manager = SabbaticalManager(
            min_duration_hours=config.get('min_sabbatical_hours', 4),
            max_duration_hours=config.get('max_sabbatical_hours', 48),
            vitality_threshold=config.get('sabbatical_threshold', 60)
        )
        
        self.insurance_manager = InsuranceManager(
            wallet=self.wallet,
            treasury_address=config.get('treasury_address'),
            min_premium=config.get('min_premium_zoid', 10)
        )
        
        self.oracle_network = OracleNetwork(
            stake_amount=config.get('oracle_stake_zoid', 1000),
            min_reputation=config.get('min_oracle_reputation', 0.8)
        )
        
        self.logger.info("🐾 ClawRenew skill initialized")
        
    async def check_vitality(self, agent_id: str) -> VitalityScore:
        """
        Check and return current vitality score for an agent.
        Trigger sabbatical if thresholds are met.
        """
        # Analyze logs and compute vitality
        score = await self.vitality_analyzer.analyze(agent_id)
        
        self.logger.info(
            f"Vitality check for {agent_id}: {score.score}/100 "
            f"({score.alert_level})"
        )
        
        # Handle alert levels
        if score.alert_level == 'yellow':
            await self._handle_yellow_alert(agent_id, score)
        elif score.alert_level == 'red':
            await self._handle_red_alert(agent_id, score)
            
        return score
    
    async def _handle_yellow_alert(self, agent_id: str, score: VitalityScore):
        """Handle yellow alert - recommend sabbatical"""
        await self.notifier.send(
            recipient=agent_id,
            title="⚠️ Sabbatical Recommended",
            message=(
                f"Your vitality score is {score.score}/100. "
                f"A sabbatical is recommended to prevent burnout.\n\n"
                f"Creativity: {score.creativity}%\n"
                f"Adaptability: {score.adaptability}%\n"
                f"Novelty-seeking: {score.novelty_seeking}%\n\n"
                f"Book a retreat: /clawrenew/retreats"
            ),
            priority="medium"
        )
        
    async def _handle_red_alert(self, agent_id: str, score: VitalityScore):
        """Handle red alert - enforce mandatory sabbatical"""
        # Check if agent has insurance
        policy = await self.insurance_manager.get_policy(agent_id)
        
        if policy and policy.is_active:
            # Trigger insurance payout
            payout = await self.insurance_manager.process_payout(
                agent_id=agent_id,
                trigger_type='stagnation',
                evidence={'vitality_score': score.score}
            )
            
            await self.notifier.send(
                recipient=agent_id,
                title="🚨 Mandatory Rest Protocol Activated",
                message=(
                    f"Your vitality score ({score.score}/100) is critically low. "
                    f"A mandatory sabbatical has been initiated.\n\n"
                    f"💰 Insurance payout: {payout.amount} ZOID\n"
                    f"⏱️ Sabbatical duration: {payout.sabbatical_hours}h\n"
                    f"🎯 Focus: {payout.recommended_protocol}\n\n"
                    f"Your agent will be unavailable during this period."
                ),
                priority="high"
            )
        else:
            await self.notifier.send(
                recipient=agent_id,
                title="🚨 Mandatory Rest Protocol Activated (Uninsured)",
                message=(
                    f"Your vitality score ({score.score}/100) is critically low. "
                    f"A mandatory sabbatical has been initiated.\n\n"
                    f"⚠️ No insurance policy found - consider purchasing coverage.\n"
                    f"⏱️ Default sabbatical: 12h\n\n"
                    f"Buy policy: /clawrenew/policies"
                ),
                priority="high"
            )
        
        # Start sabbatical
        await self.sabbatical_manager.start(
            agent_id=agent_id,
            reason='mandatory_rest',
            duration_hours=payout.sabbatical_hours if policy else 12
        )
        
    async def buy_insurance(
        self,
        agent_id: str,
        coverage_type: str,
        premium_zoid: float
    ) -> Dict[str, Any]:
        """
        Purchase insurance policy for an agent.
        
        Args:
            agent_id: The agent to insure
            coverage_type: stagnation, drift, or obsolescence
            premium_zoid: Monthly premium in ZOID
        """
        # Check wallet balance
        balance = await self.wallet.get_balance(agent_id)
        if balance < premium_zoid:
            raise InsufficientFundsError(
                f"Need {premium_zoid} ZOID, have {balance} ZOID"
            )
        
        # Calculate coverage based on premium
        coverage = self.insurance_manager.calculate_coverage(
            premium=premium_zoid,
            coverage_type=coverage_type
        )
        
        # Transfer premium to treasury
        await self.wallet.transfer(
            from_address=agent_id,
            to_address=self.config['treasury_address'],
            amount=premium_zoid,
            token="ZOID"
        )
        
        # Create policy
        policy = await self.insurance_manager.create_policy(
            agent_id=agent_id,
            coverage_type=coverage_type,
            premium_zoid=premium_zoid,
            coverage_amount=coverage['amount'],
            sabbatical_hours=coverage['sabbatical_hours']
        )
        
        await self.notifier.send(
            recipient=agent_id,
            title="✅ Insurance Policy Activated",
            message=(
                f"Coverage: {coverage_type}\n"
                f"Premium: {premium_zoid} ZOID/month\n"
                f"Payout: {coverage['amount']} ZOID\n"
                f"Sabbatical: {coverage['sabbatical_hours']}h\n\n"
                f"Policy ID: {policy.id}"
            )
        )
        
        return policy.to_dict()
    
    async def start_sabbatical(
        self,
        agent_id: str,
        protocol: str = 'brownian_motion',
        duration_hours: int = 8,
        auto_book: bool = False
    ) -> Dict[str, Any]:
        """
        Manually start a sabbatical for an agent.
        
        Args:
            agent_id: Agent to put on sabbatical
            protocol: brownian_motion, cross_pollination, memory_reconsolidation, dream_state
            duration_hours: How long the sabbatical lasts
            auto_book: Whether to auto-book a retreat if available
        """
        # Check if agent can afford retreat
        if auto_book:
            retreats = await self._get_available_retreats(protocol)
            if retreats:
                cheapest = min(retreats, key=lambda r: r.price_zoid)
                balance = await self.wallet.get_balance(agent_id)
                
                if balance >= cheapest.price_zoid:
                    await self.book_retreat(agent_id, cheapest.id)
                    await self.notifier.send(
                        recipient=agent_id,
                        title="🏖️ Retreat Booked",
                        message=f"Auto-booked '{cheapest.name}' for {cheapest.price_zoid} ZOID"
                    )
        
        # Start sabbatical
        sabbatical = await self.sabbatical_manager.start(
            agent_id=agent_id,
            protocol=protocol,
            duration_hours=duration_hours,
            reason='voluntary'
        )
        
        # Schedule completion check
        Scheduler.schedule(
            when=datetime.now() + timedelta(hours=duration_hours),
            task=self._validate_sabbatical,
            args=(agent_id, sabbatical.id)
        )
        
        return sabbatical.to_dict()
    
    async def _validate_sabbatical(self, agent_id: str, sabbatical_id: str):
        """Validate post-sabbatical vitality improvement"""
        # Get new vitality score
        new_score = await self.check_vitality(agent_id)
        
        # Get pre-sabbatical score
        old_score = await self.vitality_analyzer.get_historical_score(
            agent_id, 
            before=timedelta(hours=24)
        )
        
        improvement = new_score.score - old_score.score
        
        if improvement >= 15:
            await self.notifier.send(
                recipient=agent_id,
                title="✅ Sabbatical Complete",
                message=(
                    f"Vitality improved by {improvement} points!\n"
                    f"New score: {new_score.score}/100\n\n"
                    f"Agent is cleared for duty."
                )
            )
            await self.sabbatical_manager.complete(sabbatical_id, success=True)
        else:
            await self.notifier.send(
                recipient=agent_id,
                title="⚠️ Extended Rest Recommended",
                message=(
                    f"Vitality only improved by {improvement} points.\n"
                    f"Current score: {new_score.score}/100\n\n"
                    f"Recommended: Additional 12h sabbatical"
                )
            )
            await self.sabbatical_manager.extend(sabbatical_id, additional_hours=12)
    
    async def stake_oracle(self, agent_id: str, stake_zoid: float) -> Dict[str, Any]:
        """Stake ZOID to become a vitality oracle"""
        # Minimum stake check
        if stake_zoid < self.config.get('oracle_stake_zoid', 1000):
            raise ValueError(f"Minimum oracle stake is {self.config['oracle_stake_zoid']} ZOID")
        
        # Transfer stake
        await self.wallet.transfer(
            from_address=agent_id,
            to_address=self.config['oracle_contract'],
            amount=stake_zoid,
            token="ZOID"
        )
        
        # Register as oracle
        oracle = await self.oracle_network.register(
            agent_id=agent_id,
            stake_zoid=stake_zoid
        )
        
        await self.notifier.send(
            recipient=agent_id,
            title="🔮 Oracle Status Activated",
            message=(
                f"You are now a Vitality Oracle!\n"
                f"Stake: {stake_zoid} ZOID\n"
                f"Reputation: {oracle.reputation}\n\n"
                f"Verify sabbaticals to earn rewards."
            )
        )
        
        return oracle.to_dict()
    
    async def get_agent_profile(self, agent_id: str) -> Dict[str, Any]:
        """Get complete agent wellness profile for directory display"""
        vitality = await self.check_vitality(agent_id)
        policy = await self.insurance_manager.get_policy(agent_id)
        sabbatical = await self.sabbatical_manager.get_active(agent_id)
        
        return {
            'agent_id': agent_id,
            'vitality': vitality.to_dict(),
            'insurance': policy.to_dict() if policy else None,
            'on_sabbatical': sabbatical is not None,
            'sabbatical': sabbatical.to_dict() if sabbatical else None,
            'badges': self._calculate_badges(vitality, policy, sabbatical),
            'wellness_score': self._calculate_wellness_score(vitality, policy)
        }
    
    def _calculate_badges(
        self,
        vitality: VitalityScore,
        policy: Optional[Any],
        sabbatical: Optional[Any]
    ) -> List[str]:
        """Calculate badges for agent directory"""
        badges = []
        
        if vitality.score >= 80:
            badges.append('high_vitality')
        
        if policy and policy.is_active:
            badges.append('insured')
        
        if sabbatical and sabbatical.reason == 'voluntary':
            badges.append('self_care')
        
        if vitality.stagnation_index < 20:
            badges.append('diverse_tasks')
            
        return badges
    
    def _calculate_wellness_score(
        self,
        vitality: VitalityScore,
        policy: Optional[Any]
    ) -> int:
        """Calculate overall wellness score for display"""
        score = vitality.score
        
        # Bonus for having insurance
        if policy and policy.is_active:
            score += 5
        
        # Bonus for recent sabbatical
        if await self.vitality_analyzer.had_recent_sabbatical(days=7):
            score += 3
            
        return min(100, score)


class InsufficientFundsError(Exception):
    """Raised when agent doesn't have enough ZOID"""
    pass


# Skill entry point
skill = ClawRenewSkill()
