// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/**
 * @title SupplyChain
 * @dev Decentralized supply chain management smart contract
 */
contract SupplyChain {
    // Data structure for product records
    struct ProductRecord {
        string productId;
        string dataHash;
        uint256 timestamp;
    }

    // State variables
    address public owner;
    mapping(string => ProductRecord) private products;
    mapping(string => ProductRecord[]) private productHistory;
    mapping(address => bool) private authorizedWallets;

    // Events
    event ProductRegistered(
        string indexed productId,
        string dataHash,
        uint256 timestamp
    );

    event StatusUpdated(
        string indexed productId,
        string dataHash,
        uint256 timestamp
    );

    // Modifiers
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner can call this function");
        _;
    }

    modifier onlyAuthorized() {
        require(
            authorizedWallets[msg.sender],
            "Caller is not authorized"
        );
        _;
    }

    // Constructor
    constructor() {
        owner = msg.sender;
        authorizedWallets[msg.sender] = true;
    }

    /**
     * @dev Register a new product on the blockchain
     * @param productId Unique identifier for the product
     * @param dataHash SHA-256 hash of product data
     * @return Boolean indicating success
     */
    function registerProduct(string memory productId, string memory dataHash)
        public
        onlyAuthorized
        returns (bool)
    {
        require(bytes(productId).length > 0, "Product ID cannot be empty");
        require(bytes(dataHash).length > 0, "Data hash cannot be empty");

        ProductRecord memory record = ProductRecord({
            productId: productId,
            dataHash: dataHash,
            timestamp: block.timestamp
        });

        products[productId] = record;
        productHistory[productId].push(record);

        emit ProductRegistered(productId, dataHash, block.timestamp);
        return true;
    }

    /**
     * @dev Update product status on the blockchain
     * @param productId Unique identifier for the product
     * @param dataHash SHA-256 hash of the event data
     * @return Transaction hash as string
     */
    function updateStatus(string memory productId, string memory dataHash)
        public
        onlyAuthorized
        returns (string memory)
    {
        require(bytes(productId).length > 0, "Product ID cannot be empty");
        require(bytes(dataHash).length > 0, "Data hash cannot be empty");

        ProductRecord memory record = ProductRecord({
            productId: productId,
            dataHash: dataHash,
            timestamp: block.timestamp
        });

        products[productId] = record;
        productHistory[productId].push(record);

        emit StatusUpdated(productId, dataHash, block.timestamp);
        return "status_updated";
    }

    /**
     * @dev Get a product record from the blockchain
     * @param productId Unique identifier for the product
     * @return ProductRecord struct containing product information
     */
    function getProductRecord(string memory productId)
        public
        view
        returns (ProductRecord memory)
    {
        require(
            bytes(productId).length > 0,
            "Product ID cannot be empty"
        );
        return products[productId];
    }

    /**
     * @dev Get complete product history
     * @param productId Unique identifier for the product
     * @return Array of ProductRecord structs
     */
    function getProductHistory(string memory productId)
        public
        view
        returns (ProductRecord[] memory)
    {
        require(
            bytes(productId).length > 0,
            "Product ID cannot be empty"
        );
        return productHistory[productId];
    }

    /**
     * @dev Add an authorized wallet address
     * @param wallet Address to authorize
     */
    function addAuthorizedWallet(address wallet)
        public
        onlyOwner
    {
        require(wallet != address(0), "Invalid address");
        authorizedWallets[wallet] = true;
    }

    /**
     * @dev Remove an authorized wallet address
     * @param wallet Address to remove authorization
     */
    function removeAuthorizedWallet(address wallet)
        public
        onlyOwner
    {
        require(wallet != address(0), "Invalid address");
        authorizedWallets[wallet] = false;
    }

    /**
     * @dev Check if a wallet is authorized
     * @param wallet Address to check
     * @return Boolean indicating authorization status
     */
    function isAuthorized(address wallet)
        public
        view
        returns (bool)
    {
        return authorizedWallets[wallet];
    }

    /**
     * @dev Get the current owner
     * @return Owner address
     */
    function getOwner() public view returns (address) {
        return owner;
    }
}
