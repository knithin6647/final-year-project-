from django.shortcuts import render
from django.http import HttpResponse
from datetime import date
import json
from web3 import Web3
import lattice.falcon
import pickle
import base64
import pyaes, pbkdf2


#----------------------------------------------------------
# 🔴 MUST BE AT TOP (after imports)

def readDetails(contract_type):
    global details
    details = ""

    try:
        web3 = getWeb3()
        contract = getContract(web3)

        print("👉 Using Contract Address:", CONTRACT_ADDRESS)

        code = web3.eth.get_code(web3.to_checksum_address(CONTRACT_ADDRESS))
        if code == b'':
            raise Exception("❌ Contract NOT deployed at this address")

        if contract_type == "users":
            details = contract.functions.getUsers().call()

        elif contract_type in ["verify", "upload"]:
            details = contract.functions.verifySignature().call()

        print("✅ Blockchain Data:", details)

    except Exception as e:
        print("❌ Blockchain Read Error:", str(e))
        details = ""

# ---------------- GLOBAL ----------------
uname = ""
details = ""

CONTRACT_ADDRESS = "0xc7A152397D6d26F36cF94234E7e22756cCD97Ea2"

CONTRACT_ABI = [
    {
        "inputs": [],
        "stateMutability": "nonpayable",
        "type": "constructor"
    },
    {
        "inputs": [],
        "name": "signatures",
        "outputs": [
            {
                "internalType": "string",
                "name": "",
                "type": "string"
            }
        ],
        "stateMutability": "view",
        "type": "function",
        "constant": True
    },
    {
        "inputs": [],
        "name": "users",
        "outputs": [
            {
                "internalType": "string",
                "name": "",
                "type": "string"
            }
        ],
        "stateMutability": "view",
        "type": "function",
        "constant": True
    },
    {
        "inputs": [
            {
                "internalType": "string",
                "name": "u",
                "type": "string"
            }
        ],
        "name": "addUsers",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "getUsers",
        "outputs": [
            {
                "internalType": "string",
                "name": "",
                "type": "string"
            }
        ],
        "stateMutability": "view",
        "type": "function",
        "constant": True
    },
    {
        "inputs": [
            {
                "internalType": "string",
                "name": "lr",
                "type": "string"
            }
        ],
        "name": "uploadSignatute",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "verifySignature",
        "outputs": [
            {
                "internalType": "string",
                "name": "",
                "type": "string"
            }
        ],
        "stateMutability": "view",
        "type": "function",
        "constant": True
    }
]

# ---------------- WEB3 CONNECTION ----------------
def getWeb3():
    web3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

    if not web3.is_connected():
        raise Exception("⚠️ Ganache not running on port 8545")

    accounts = web3.eth.accounts
    if len(accounts) == 0:
        raise Exception("⚠️ No accounts found in Ganache")

    print("✅ Connected to Ganache")
    print("Chain ID:", web3.eth.chain_id)
    print("Accounts:", accounts)

    web3.eth.defaultAccount = accounts[0]
    return web3

def getContract(web3):
    return web3.eth.contract(
        address=web3.to_checksum_address(CONTRACT_ADDRESS),
        abi=CONTRACT_ABI
    )
# ---------------- ENCRYPTION ----------------
def getKey():
    password = "s3cr3t*c0d3"
    salt = "76895"
    return pbkdf2.PBKDF2(password, salt).read(32)

def encrypt(text):
    aes = pyaes.AESModeOfOperationCTR(getKey())
    return aes.encrypt(text)

def decrypt(enc):
    aes = pyaes.AESModeOfOperationCTR(getKey())
    return aes.decrypt(enc)

# ---------------- SIGNATURE KEYS ----------------
sk = lattice.falcon.SecretKey(512)
pk = lattice.falcon.PublicKey(sk)

# ---------------- BLOCKCHAIN READ ----------------

# ---------------- BLOCKCHAIN WRITE ----------------
def saveDataBlockChain(currentData, contract_type):
    global details

    try:
        web3 = getWeb3()
        contract = getContract(web3)

        readDetails(contract_type)
        details += currentData

        if contract_type == "users":
            tx = contract.functions.addUsers(details).transact({
    'from': web3.eth.accounts[0]
})

        elif contract_type == "upload":
            tx = contract.functions.uploadSignatute(details).transact({
                'from': web3.eth.accounts[0] 
            })

        web3.eth.wait_for_transaction_receipt(tx)
        print("Transaction Success")

    except Exception as e:
        print("Blockchain Write Error:", e)

# ---------------- PAGES ----------------
def index(request):
    return render(request, "index.html")

def UserLogin(request):
    return render(request, "Login.html")

def Signup(request):
    return render(request, "Signup.html")

def ApplyLoan(request):
    return render(request, "ApplyLoan.html")

# ---------------- SIGNUP ----------------
def SignupClicked(request):
    global details

    username = request.POST.get("t1")
    password = request.POST.get("t2")
    contact = request.POST.get("t3")
    email = request.POST.get("t4")
    address = request.POST.get("t5")

    readDetails("users")

    if len(details) > 0:
        details = base64.b64decode(details.encode()).decode()

    rows = details.split("\n")
    for row in rows:
        if row:
            arr = row.split("#")
            if arr[1] == username:
                return render(request, "Signup.html", {"data": "Username already exists"})

    data = f"{username}#{password}#{contact}#{email}#{address}\n"
    data = base64.b64encode(data.encode()).decode()

    saveDataBlockChain(data, "users")

    return render(request, "Signup.html", {"data": "Signup Successful"})

# ---------------- LOGIN ----------------
def UserLoginAction(request):
    global uname, details

    username = request.POST.get("t1")
    password = request.POST.get("t2")

    readDetails("users")

    if len(details) > 0:
        details = base64.b64decode(details.encode()).decode()

    rows = details.split("\n")

    for row in rows:
        if row:
            arr = row.split("#")
            if arr[0] == username and arr[1] == password:
                uname = username
                return render(request, "UserHome.html", {"data": "Welcome " + username})

    return render(request, "Login.html", {"data": "Invalid Login"})

# ---------------- APPLY LOAN ----------------
def ApplyLoanAction(request):
    global uname

    with open("model/sk.txt", "rb") as file:
        sk = pickle.load(file)

    loan_type = request.POST.get("t1")
    desc = request.POST.get("t2")
    amount = float(request.POST.get("t3"))
    emi = int(request.POST.get("t4"))

    emi_amount = amount / emi
    today = date.today()

    readDetails("upload")
    rows = details.split("\n")

    loan_id = len(rows)

    output = "<table border=1><tr><th>EMI</th><th>Amount</th><th>Signature</th></tr>"
    data = ""

    for i in range(emi):
        msg = f"{i+1} {emi_amount}"
        sig = base64.b64encode(sk.sign(msg.encode())).decode()

        data += f"{loan_id}#{today}#{uname}#{loan_type}#{desc}#{amount}#{i+1}#{emi_amount}#{sig}\n"

        output += f"<tr><td>{i+1}</td><td>{emi_amount}</td><td>{sig}</td></tr>"

    saveDataBlockChain(data, "upload")

    output += "</table>"
    return render(request, "UserHome.html", {"data": output})

# ---------------- VERIFY ----------------
def Verification(request):
    global uname

    readDetails("verify")
    rows = details.split("\n")

    output = "<table border=1>"

    for row in rows:
        if row:
            arr = row.split("#")
            if arr[2] == uname:
                output += f"<tr><td>{arr[0]}</td><td>{arr[6]}</td>"
                output += f"<td><a href='verifyPayment?lid={arr[0]}&emino={arr[6]}'>Verify</a></td></tr>"

    output += "</table>"
    return render(request, "UserHome.html", {"data": output})

def verifyPayment(request):
    global uname

    loan_id = request.GET["lid"]
    emi_no = request.GET["emino"]

    readDetails("verify")
    rows = details.split("\n")

    with open("model/pk.txt", "rb") as file:
        pk = pickle.load(file)

    result = "Verification Failed"

    for row in rows:
        if row:
            arr = row.split("#")
            if arr[0] == loan_id and arr[6] == emi_no and arr[2] == uname:
                msg = arr[6] + " " + arr[7]
                sig = base64.b64decode(arr[8])
                if pk.verify(msg.encode(), sig):
                    result = "✅ Payment Verified"
                    break

    return render(request, "UserHome.html", {"data": result})