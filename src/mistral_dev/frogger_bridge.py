#!/usr/bin/env python3
"""
FROGGER PROTOCOL BRIDGE FOR MISTRAL DEVELOPER
=============================================
Extends the proven Frogger protocol to coordinate between:
- Claude Code terminals
- Mistral strategist terminals
- CLAWD terminals
- Any Frogger-enabled terminal

This enables master instruction distribution and multi-terminal orchestration.
"""

import asyncio
import json
import time
import uuid
import websockets
import logging
from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum

from .schemas import Task, Plan, ExecutionProposal, ExecutionResult

logger = logging.getLogger(__name__)


class FroggerNodeType(Enum):
    """Types of nodes in the Frogger network"""
    MISTRAL_STRATEGIST = "mistral_strategist"
    CLAUDE_EXECUTOR = "claude_executor"
    CLAUDE_CODE = "claude_code"
    CLAWD_TERMINAL = "clawd_terminal"
    ORCHESTRATOR = "orchestrator"


class FroggerMessageType(Enum):
    """Extended Frogger message types for Mistral Developer"""
    HANDSHAKE = "handshake"
    MASTER_INSTRUCTION = "master_instruction"
    TASK_ASSIGNMENT = "task_assignment"
    PLAN_DISTRIBUTION = "plan_distribution"
    PROPOSAL_REVIEW = "proposal_review"
    EXECUTION_COORDINATION = "execution_coordination"
    STATUS_SYNC = "status_sync"
    TERMINAL_DISCOVERY = "terminal_discovery"
    CAPABILITY_EXCHANGE = "capability_exchange"


@dataclass
class FroggerTerminalInfo:
    """Information about a Frogger-enabled terminal"""
    node_id: str
    node_type: FroggerNodeType
    hostname: str
    port: int
    capabilities: List[str] = field(default_factory=list)
    last_seen: float = field(default_factory=time.time)
    current_tasks: List[str] = field(default_factory=list)
    status: str = "active"


@dataclass
class FroggerMessage:
    """Extended Frogger message for Mistral Developer coordination"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    message_type: FroggerMessageType = FroggerMessageType.STATUS_SYNC
    sender_id: str = ""
    sender_type: FroggerNodeType = FroggerNodeType.ORCHESTRATOR
    target_id: Optional[str] = None  # None for broadcast
    payload: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    master_instruction_id: Optional[str] = None  # For tracking master instruction chains


class MistralFroggerNode:
    """
    Mistral-enabled Frogger node that can coordinate with Claude Code terminals
    """

    def __init__(self, node_id: str, node_type: FroggerNodeType, port: int = 8765):
        self.node_id = node_id
        self.node_type = node_type
        self.port = port
        self.hostname = "localhost"

        # Network state
        self.connected_terminals: Dict[str, FroggerTerminalInfo] = {}
        self.websocket_server = None
        self.client_connections: Set[websockets.WebSocketServerProtocol] = set()
        self.running = False

        # Mistral Developer integration
        self.active_master_instructions: Dict[str, str] = {}
        self.task_assignments: Dict[str, Task] = {}
        self.execution_state: Dict[str, Any] = {}

        # Capabilities
        self.capabilities = self._get_node_capabilities()

    def _get_node_capabilities(self) -> List[str]:
        """Get capabilities based on node type"""
        base_caps = ["frogger_protocol", "multi_terminal_coordination"]

        if self.node_type == FroggerNodeType.MISTRAL_STRATEGIST:
            return base_caps + ["strategic_planning", "risk_assessment", "task_breakdown", "oversight"]
        elif self.node_type == FroggerNodeType.CLAUDE_EXECUTOR:
            return base_caps + ["code_generation", "proposal_creation", "technical_implementation"]
        elif self.node_type == FroggerNodeType.CLAUDE_CODE:
            return base_caps + ["file_operations", "git_operations", "system_commands", "tool_execution"]
        elif self.node_type == FroggerNodeType.ORCHESTRATOR:
            return base_caps + ["master_instruction_distribution", "network_orchestration", "load_balancing"]
        else:
            return base_caps

    async def start_frogger_node(self):
        """Start the Frogger node server"""
        if self.running:
            logger.warning(f"Frogger node {self.node_id} already running")
            return

        self.running = True
        logger.info(f"Starting Frogger node {self.node_id} ({self.node_type.value}) on port {self.port}")

        try:
            # Start WebSocket server for Frogger protocol
            self.websocket_server = await websockets.serve(
                self._handle_frogger_connection,
                self.hostname,
                self.port
            )

            # Start background coordination tasks
            asyncio.create_task(self._terminal_discovery_loop())
            asyncio.create_task(self._status_sync_loop())

            logger.info(f"Frogger node {self.node_id} ready for multi-terminal coordination")

        except Exception as e:
            logger.error(f"Failed to start Frogger node {self.node_id}: {e}")
            self.running = False
            raise

    async def _handle_frogger_connection(self, websocket, path):
        """Handle incoming Frogger connections from other terminals"""
        self.client_connections.add(websocket)
        logger.info(f"New Frogger connection to {self.node_id}")

        try:
            async for message in websocket:
                await self._process_frogger_message(message, websocket)
        except websockets.exceptions.ConnectionClosed:
            logger.info(f"Frogger connection closed to {self.node_id}")
        except Exception as e:
            logger.error(f"Frogger connection error: {e}")
        finally:
            self.client_connections.discard(websocket)

    async def _process_frogger_message(self, raw_message: str, websocket):
        """Process incoming Frogger protocol messages"""
        try:
            message_data = json.loads(raw_message)
            message = FroggerMessage(**message_data)

            # Route message based on type
            if message.message_type == FroggerMessageType.HANDSHAKE:
                await self._handle_handshake(message, websocket)
            elif message.message_type == FroggerMessageType.MASTER_INSTRUCTION:
                await self._handle_master_instruction(message)
            elif message.message_type == FroggerMessageType.TASK_ASSIGNMENT:
                await self._handle_task_assignment(message)
            elif message.message_type == FroggerMessageType.TERMINAL_DISCOVERY:
                await self._handle_terminal_discovery(message, websocket)
            elif message.message_type == FroggerMessageType.CAPABILITY_EXCHANGE:
                await self._handle_capability_exchange(message, websocket)
            else:
                logger.warning(f"Unknown Frogger message type: {message.message_type}")

        except Exception as e:
            logger.error(f"Error processing Frogger message: {e}")

    async def _handle_handshake(self, message: FroggerMessage, websocket):
        """Handle Frogger handshake from other terminals"""
        sender_info = message.payload.get("terminal_info", {})

        # Register the terminal
        terminal = FroggerTerminalInfo(
            node_id=message.sender_id,
            node_type=FroggerNodeType(sender_info.get("type", "unknown")),
            hostname=sender_info.get("hostname", "unknown"),
            port=sender_info.get("port", 0),
            capabilities=sender_info.get("capabilities", [])
        )

        self.connected_terminals[message.sender_id] = terminal

        # Send handshake response
        response = FroggerMessage(
            message_type=FroggerMessageType.HANDSHAKE,
            sender_id=self.node_id,
            sender_type=self.node_type,
            target_id=message.sender_id,
            payload={
                "status": "accepted",
                "terminal_info": {
                    "node_id": self.node_id,
                    "type": self.node_type.value,
                    "hostname": self.hostname,
                    "port": self.port,
                    "capabilities": self.capabilities
                }
            }
        )

        await websocket.send(json.dumps(response.__dict__))
        logger.info(f"Handshake completed with {message.sender_id} ({terminal.node_type.value})")

    async def _handle_master_instruction(self, message: FroggerMessage):
        """Handle master instruction distribution across terminals"""
        instruction_id = message.payload.get("instruction_id")
        instruction_text = message.payload.get("instruction")
        target_capabilities = message.payload.get("required_capabilities", [])

        self.active_master_instructions[instruction_id] = instruction_text

        # Find suitable terminals for this instruction
        suitable_terminals = []
        for terminal_id, terminal in self.connected_terminals.items():
            if any(cap in terminal.capabilities for cap in target_capabilities):
                suitable_terminals.append(terminal)

        logger.info(f"Master instruction {instruction_id}: distributing to {len(suitable_terminals)} terminals")

        # Broadcast to suitable terminals
        for terminal in suitable_terminals:
            distribution_message = FroggerMessage(
                message_type=FroggerMessageType.MASTER_INSTRUCTION,
                sender_id=self.node_id,
                sender_type=self.node_type,
                target_id=terminal.node_id,
                master_instruction_id=instruction_id,
                payload={
                    "instruction_id": instruction_id,
                    "instruction": instruction_text,
                    "role_assignment": self._determine_role_for_terminal(terminal, target_capabilities)
                }
            )

            await self._send_to_terminal(terminal.node_id, distribution_message)

    def _determine_role_for_terminal(self, terminal: FroggerTerminalInfo, required_caps: List[str]) -> str:
        """Determine what role a terminal should play in executing master instruction"""
        if terminal.node_type == FroggerNodeType.MISTRAL_STRATEGIST:
            return "strategic_planning"
        elif terminal.node_type == FroggerNodeType.CLAUDE_EXECUTOR:
            return "technical_execution"
        elif terminal.node_type == FroggerNodeType.CLAUDE_CODE:
            return "system_operations"
        elif terminal.node_type == FroggerNodeType.CLAWD_TERMINAL:
            return "specialized_processing"
        else:
            return "general_support"

    async def distribute_master_instruction(self, instruction: str, required_capabilities: List[str] = None) -> str:
        """
        Distribute a master instruction across the Frogger network
        """
        instruction_id = str(uuid.uuid4())

        message = FroggerMessage(
            message_type=FroggerMessageType.MASTER_INSTRUCTION,
            sender_id=self.node_id,
            sender_type=self.node_type,
            master_instruction_id=instruction_id,
            payload={
                "instruction_id": instruction_id,
                "instruction": instruction,
                "required_capabilities": required_capabilities or ["general"],
                "coordination_mode": "collaborative"
            }
        )

        await self._broadcast_message(message)
        logger.info(f"Distributed master instruction {instruction_id} across Frogger network")

        return instruction_id

    async def coordinate_task_execution(self, task: Task) -> str:
        """
        Coordinate task execution across multiple terminals via Frogger
        """
        coordination_id = str(uuid.uuid4())

        # Determine which terminals should handle which aspects
        strategic_terminals = [t for t in self.connected_terminals.values()
                             if t.node_type == FroggerNodeType.MISTRAL_STRATEGIST]
        execution_terminals = [t for t in self.connected_terminals.values()
                             if t.node_type in [FroggerNodeType.CLAUDE_EXECUTOR, FroggerNodeType.CLAUDE_CODE]]

        # Send task to strategic terminals for planning
        for terminal in strategic_terminals:
            planning_message = FroggerMessage(
                message_type=FroggerMessageType.TASK_ASSIGNMENT,
                sender_id=self.node_id,
                sender_type=self.node_type,
                target_id=terminal.node_id,
                payload={
                    "coordination_id": coordination_id,
                    "task": task.model_dump(),
                    "role": "strategic_planning"
                }
            )
            await self._send_to_terminal(terminal.node_id, planning_message)

        logger.info(f"Coordinated task {task.id} execution across {len(strategic_terminals + execution_terminals)} terminals")
        return coordination_id

    async def _send_to_terminal(self, terminal_id: str, message: FroggerMessage):
        """Send message to specific terminal"""
        # In a full implementation, this would route to the specific terminal
        # For now, broadcast to all connections (terminals will filter by target_id)
        await self._broadcast_message(message)

    async def _broadcast_message(self, message: FroggerMessage):
        """Broadcast message to all connected terminals"""
        if self.client_connections:
            message_json = json.dumps(message.__dict__)
            await asyncio.gather(
                *[conn.send(message_json) for conn in self.client_connections],
                return_exceptions=True
            )

    async def _terminal_discovery_loop(self):
        """Periodically discover new Frogger terminals on the network"""
        while self.running:
            try:
                # Send discovery broadcast
                discovery_message = FroggerMessage(
                    message_type=FroggerMessageType.TERMINAL_DISCOVERY,
                    sender_id=self.node_id,
                    sender_type=self.node_type,
                    payload={
                        "discovering": True,
                        "capabilities": self.capabilities
                    }
                )

                await self._broadcast_message(discovery_message)
                await asyncio.sleep(30)  # Discovery every 30 seconds

            except Exception as e:
                logger.error(f"Terminal discovery error: {e}")
                await asyncio.sleep(30)

    async def _status_sync_loop(self):
        """Sync status with connected terminals"""
        while self.running:
            try:
                status_message = FroggerMessage(
                    message_type=FroggerMessageType.STATUS_SYNC,
                    sender_id=self.node_id,
                    sender_type=self.node_type,
                    payload={
                        "status": "active",
                        "active_tasks": len(self.task_assignments),
                        "connected_terminals": len(self.connected_terminals),
                        "capabilities": self.capabilities
                    }
                )

                await self._broadcast_message(status_message)
                await asyncio.sleep(60)  # Status sync every minute

            except Exception as e:
                logger.error(f"Status sync error: {e}")
                await asyncio.sleep(60)

    async def get_network_status(self) -> Dict[str, Any]:
        """Get comprehensive status of the Frogger network"""
        return {
            "node_id": self.node_id,
            "node_type": self.node_type.value,
            "connected_terminals": len(self.connected_terminals),
            "active_instructions": len(self.active_master_instructions),
            "terminal_types": {
                node_type.value: len([t for t in self.connected_terminals.values() if t.node_type == node_type])
                for node_type in FroggerNodeType
            },
            "capabilities": self.capabilities,
            "terminals": {
                t.node_id: {
                    "type": t.node_type.value,
                    "capabilities": t.capabilities,
                    "status": t.status,
                    "last_seen": t.last_seen
                } for t in self.connected_terminals.values()
            }
        }


class MistralFroggerOrchestrator:
    """
    Master orchestrator that coordinates Mistral strategists with Claude executors
    via the Frogger protocol
    """

    def __init__(self, orchestrator_id: str = "mistral_frogger_central"):
        self.orchestrator_id = orchestrator_id
        self.frogger_node = MistralFroggerNode(
            orchestrator_id,
            FroggerNodeType.ORCHESTRATOR,
            port=8766
        )
        self.master_instruction_queue: List[str] = []

    async def start_orchestration(self):
        """Start the Frogger-enabled Mistral orchestration"""
        logger.info("🐸 Starting Mistral-Frogger Orchestration System")
        await self.frogger_node.start_frogger_node()

        # Start master instruction processing
        asyncio.create_task(self._process_master_instructions())

        logger.info("🧠 Mistral-Frogger orchestration ready for multi-terminal coordination")

    async def submit_master_instruction(self, instruction: str, required_capabilities: List[str] = None) -> str:
        """Submit a master instruction for coordinated execution"""
        instruction_id = await self.frogger_node.distribute_master_instruction(
            instruction, required_capabilities
        )

        self.master_instruction_queue.append(instruction_id)
        return instruction_id

    async def coordinate_development_task(self, goal: str, acceptance_criteria: List[str]) -> str:
        """
        Coordinate a development task across Mistral strategists and Claude executors
        """
        task = Task(
            id=str(uuid.uuid4()),
            goal=goal,
            acceptance=acceptance_criteria
        )

        return await self.frogger_node.coordinate_task_execution(task)

    async def _process_master_instructions(self):
        """Process the master instruction queue"""
        while self.frogger_node.running:
            try:
                if self.master_instruction_queue:
                    # Process instructions (placeholder for now)
                    logger.info(f"Processing {len(self.master_instruction_queue)} master instructions")

                await asyncio.sleep(10)

            except Exception as e:
                logger.error(f"Master instruction processing error: {e}")
                await asyncio.sleep(10)


# Integration functions for existing Mistral Developer system

async def create_frogger_enabled_mistral_node(node_type: FroggerNodeType = FroggerNodeType.MISTRAL_STRATEGIST) -> MistralFroggerNode:
    """Create a Frogger-enabled Mistral node"""
    node_id = f"mistral_{node_type.value}_{uuid.uuid4().hex[:8]}"
    node = MistralFroggerNode(node_id, node_type)
    await node.start_frogger_node()
    return node


async def demo_frogger_mistral_coordination():
    """Demo the Frogger-Mistral coordination system"""
    print("🐸 FROGGER + MISTRAL DEVELOPER COORDINATION DEMO")
    print("=" * 60)

    # Create orchestrator
    orchestrator = MistralFroggerOrchestrator()
    await orchestrator.start_orchestration()

    # Submit test master instruction
    instruction_id = await orchestrator.submit_master_instruction(
        "Create a REST API with authentication",
        required_capabilities=["strategic_planning", "code_generation", "system_operations"]
    )

    print(f"📋 Master instruction submitted: {instruction_id}")

    # Get network status
    status = await orchestrator.frogger_node.get_network_status()
    print(f"🌐 Frogger network status: {status}")

    return orchestrator


if __name__ == "__main__":
    asyncio.run(demo_frogger_mistral_coordination())