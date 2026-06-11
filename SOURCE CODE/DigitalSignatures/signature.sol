pragma solidity >= 0.8.11 <= 0.8.11;
//create loan contract 
contract signature {
    string public users;
    string public signatures;

    //method to save user signup details
    function addUsers(string memory u) public {
        users = u;	
    }
    //get user signup details
    function getUsers() public view returns (string memory) {
        return users;
    }
    //call this function to apply for loan and upload signatures
    function uploadSignatute(string memory lr) public {
         signatures = lr;	
    }
    //verify loan signature
    function verifySignature() public view returns (string memory) {
        return signatures;
    }
    
    constructor() public {
        users = "";
	signatures = "";
    }
}