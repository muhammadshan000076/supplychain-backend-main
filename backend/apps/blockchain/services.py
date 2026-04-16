"""
Blockchain service for smart contract interactions.
"""
import hashlib
import logging
from django.conf import settings
from web3 import Web3
from apps.blockchain.contracts import SUPPLY_CHAIN_ABI

logger = logging.getLogger(__name__)


class BlockchainService:
    """
    Service for blockchain operations using web3.py
    """

    def __init__(self):
        """Initialize blockchain service with web3 connection."""
        self.rpc_url = settings.BLOCKCHAIN_RPC_URL
        self.contract_address = settings.SMART_CONTRACT_ADDRESS
        self.authorized_wallet = settings.AUTHORIZED_WALLET_ADDRESS
        self.private_key = settings.WALLET_PRIVATE_KEY

        try:
            self.web3 = Web3(Web3.HTTPProvider(self.rpc_url))
            if self.web3.is_connected():
                logger.info("Connected to blockchain")
            else:
                logger.warning("Failed to connect to blockchain")
        except Exception as e:
            logger.error(f"Blockchain connection error: {str(e)}")
            self.web3 = None

    def is_connected(self):
        """Check if blockchain is connected."""
        return self.web3 is not None and self.web3.is_connected()

    def get_contract(self):
        """Get contract instance."""
        if not self.is_connected():
            logger.error("Blockchain not connected")
            return None

        try:
            contract = self.web3.eth.contract(
                address=Web3.to_checksum_address(self.contract_address),
                abi=SUPPLY_CHAIN_ABI
            )
            return contract
        except Exception as e:
            logger.error(f"Error getting contract: {str(e)}")
            return None

    def hash_data(self, data):
        """Hash data using SHA-256."""
        return hashlib.sha256(str(data).encode()).hexdigest()

    def register_product(self, product_id, product_data):
        """
        Register a product on the blockchain.
        
        Args:
            product_id: UUID of the product
            product_data: Dictionary containing product information
        
        Returns:
            Transaction hash or None if failed
        """
        if not self.is_connected():
            logger.error("Blockchain not connected for product registration")
            return None

        try:
            data_hash = self.hash_data(product_data)
            contract = self.get_contract()

            if not contract:
                logger.error("Failed to get contract for registration")
                return None

            # Build transaction
            tx_data = contract.functions.registerProduct(
                product_id,
                data_hash
            ).build_transaction({
                'from': Web3.to_checksum_address(self.authorized_wallet),
                'nonce': self.web3.eth.get_transaction_count(
                    Web3.to_checksum_address(self.authorized_wallet)
                ),
            })

            # Sign transaction
            signed_tx = self.web3.eth.account.sign_transaction(
                tx_data,
                self.private_key
            )

            # Send transaction
            tx_hash = self.web3.eth.send_raw_transaction(signed_tx.rawTransaction)
            tx_receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash)

            logger.info(f"Product {product_id} registered on blockchain: {tx_hash.hex()}")
            return tx_hash.hex()

        except Exception as e:
            logger.error(f"Error registering product on blockchain: {str(e)}")
            return None

    def update_product_status(self, product_id, event_data):
        """
        Update product status on the blockchain.
        
        Args:
            product_id: UUID of the product
            event_data: Dictionary containing event information
        
        Returns:
            Transaction hash or None if failed
        """
        if not self.is_connected():
            logger.error("Blockchain not connected for status update")
            return None

        try:
            data_hash = self.hash_data(event_data)
            contract = self.get_contract()

            if not contract:
                logger.error("Failed to get contract for status update")
                return None

            # Build transaction
            tx_data = contract.functions.updateStatus(
                product_id,
                data_hash
            ).build_transaction({
                'from': Web3.to_checksum_address(self.authorized_wallet),
                'nonce': self.web3.eth.get_transaction_count(
                    Web3.to_checksum_address(self.authorized_wallet)
                ),
            })

            # Sign transaction
            signed_tx = self.web3.eth.account.sign_transaction(
                tx_data,
                self.private_key
            )

            # Send transaction
            tx_hash = self.web3.eth.send_raw_transaction(signed_tx.rawTransaction)
            tx_receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash)

            logger.info(f"Product {product_id} status updated on blockchain: {tx_hash.hex()}")
            return tx_hash.hex()

        except Exception as e:
            logger.error(f"Error updating product status on blockchain: {str(e)}")
            return None

    def get_product_record(self, product_id):
        """
        Get product record from blockchain.
        
        Args:
            product_id: UUID of the product
        
        Returns:
            Product record or None if failed
        """
        if not self.is_connected():
            logger.error("Blockchain not connected for product retrieval")
            return None

        try:
            contract = self.get_contract()

            if not contract:
                logger.error("Failed to get contract for product retrieval")
                return None

            record = contract.functions.getProductRecord(product_id).call()
            return {
                'product_id': record[0],
                'data_hash': record[1],
                'timestamp': record[2],
            }

        except Exception as e:
            logger.error(f"Error getting product record from blockchain: {str(e)}")
            return None

    def get_product_history(self, product_id):
        """
        Get product history from blockchain.
        
        Args:
            product_id: UUID of the product
        
        Returns:
            List of product records or None if failed
        """
        if not self.is_connected():
            logger.error("Blockchain not connected for history retrieval")
            return None

        try:
            contract = self.get_contract()

            if not contract:
                logger.error("Failed to get contract for history retrieval")
                return None

            records = contract.functions.getProductHistory(product_id).call()
            return [
                {
                    'product_id': record[0],
                    'data_hash': record[1],
                    'timestamp': record[2],
                }
                for record in records
            ]

        except Exception as e:
            logger.error(f"Error getting product history from blockchain: {str(e)}")
            return None
