from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
from django.core.files.storage import FileSystemStorage
import os
from datetime import date
import json
from web3 import Web3, HTTPProvider
import lattice.falcon
import pickle
import base64
import pyaes, pbkdf2, binascii, os, secrets

global uname
details=''

def getKey(): #generating key with PBKDF2 for AES
    password = "s3cr3t*c0d3"
    passwordSalt = '76895'
    key = pbkdf2.PBKDF2(password, passwordSalt).read(32)
    return key

def encrypt(plaintext): #AES data encryption
    aes = pyaes.AESModeOfOperationCTR(getKey(), pyaes.Counter(31129547035000047302952433967654195398124239844566322884172163637846056248223))
    ciphertext = aes.encrypt(plaintext)
    return ciphertext

def decrypt(enc): #AES data decryption
    aes = pyaes.AESModeOfOperationCTR(getKey(), pyaes.Counter(31129547035000047302952433967654195398124239844566322884172163637846056248223))
    decrypted = aes.decrypt(enc)
    return decrypted

sk = lattice.falcon.SecretKey(512) #generate secret key
pk = lattice.falcon.PublicKey(sk)#generate public key for verification

def readDetails(contract_type):
    global details
    details = ""
    print(contract_type+"======================")
    blockchain_address = 'http://127.0.0.1:9545' #Blokchain connection IP
    web3 = Web3(HTTPProvider(blockchain_address))
    web3.eth.defaultAccount = web3.eth.accounts[0]
    compiled_contract_path = 'signature.json' #Signature contract code
    deployed_contract_address = '0xE1071ad271410500F85BE057968aE484bDBcB1C9' #hash address to access CrowdLoan contract
    with open(compiled_contract_path) as file:
        contract_json = json.load(file)  # load contract info as JSON
        contract_abi = contract_json['abi']  # fetch contract's abi - necessary to call its functions
    file.close()
    contract = web3.eth.contract(address=deployed_contract_address, abi=contract_abi) #now calling contract to access data
    if contract_type == 'users':
        details = contract.functions.getUsers().call()
    if contract_type == 'verify':
        details = contract.functions.verifySignature().call()
    print(details)    

def saveDataBlockChain(currentData, contract_type):
    global details
    global contract
    details = ""
    blockchain_address = 'http://127.0.0.1:9545'
    web3 = Web3(HTTPProvider(blockchain_address))
    web3.eth.defaultAccount = web3.eth.accounts[0]
    compiled_contract_path = 'signature.json' #Signature contract file
    deployed_contract_address = '0xE1071ad271410500F85BE057968aE484bDBcB1C9' #contract address
    with open(compiled_contract_path) as file:
        contract_json = json.load(file)  # load contract info as JSON
        contract_abi = contract_json['abi']  # fetch contract's abi - necessary to call its functions
    file.close()
    contract = web3.eth.contract(address=deployed_contract_address, abi=contract_abi)
    readDetails(contract_type)
    if contract_type == 'users':
        details+=currentData
        msg = contract.functions.addUsers(details).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
    if contract_type == 'upload':
        details+=currentData
        msg = contract.functions.uploadSignatute(details).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)

def verifyPayment(request):
    if request.method == 'GET':
        global uname
        loan_id = request.GET['lid']
        emi_no = request.GET['emino']
        readDetails("verify")
        rows = details.split("\n")
        with open('model/pk.txt', 'rb') as file:
            pk = pickle.load(file)
        file.close()
        verified_ouput = "Unable to verify"
        for i in range(len(rows)-1):
            arr = rows[i].split("#")
            if arr[0] == loan_id and arr[6] == emi_no and arr[2] == uname:
                msg = arr[6]+" "+arr[7]
                signature = base64.b64decode(arr[8].encode())
                verify = pk.verify(msg.encode(), signature)
                if verify:
                    verified_ouput = "Payment Verified with Signature : "+str(arr[8])
                    break
        context= {'data': verified_ouput}        
        return render(request, 'UserHome.html', context)            
        

def Verification(request):
    if request.method == 'GET':
        global uname
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Loan ID</font></th>'
        output+='<th><font size=3 color=black>Applied Date</font></th>'
        output+='<th><font size=3 color=black>Username</font></th>'
        output+='<th><font size=3 color=black>Loan Type</font></th>'
        output+='<th><font size=3 color=black>Description</font></th>'
        output+='<th><font size=3 color=black>Amount</font></th>'
        output+='<th><font size=3 color=black>EMI No</font></th>'
        output+='<th><font size=3 color=black>EMI Amount</font></th>'
        output+='<th><font size=3 color=black>Verified Signature for Payment</font></th></tr>'
        readDetails("verify")
        rows = details.split("\n")
        for i in range(len(rows)-1):
            arr = rows[i].split("#")
            if arr[2] == uname:
                output+='<tr><td><font size=3 color=black>'+arr[0]+'</font></td>'
                output+='<td><font size=3 color=black>'+arr[1]+'</font></td>'
                output+='<td><font size=3 color=black>'+arr[2]+'</font></td>'
                output+='<td><font size=3 color=black>'+arr[3]+'</font></td>'
                output+='<td><font size=3 color=black>'+arr[4]+'</font></td>'
                output+='<td><font size=3 color=black>'+arr[5]+'</font></td>'
                output+='<td><font size=3 color=black>'+arr[6]+'</font></td>'
                output+='<td><font size=3 color=black>'+arr[7]+'</font></td>'
                output+='<td><a href=\'verifyPayment?lid='+arr[0]+'&emino='+arr[6]+'\'><font size=3 color=black>Click Here to Verify</font></a></td></tr>'
        output += "</table><br/><br/><br/><br/>"        
        context= {'data': output}        
        return render(request, 'UserHome.html', context)             

def UserLogin(request):
    if request.method == 'GET':
       return render(request, 'Login.html', {})

def index(request):
    if request.method == 'GET':
       return render(request, 'index.html', {})

def Signup(request):
    if request.method == 'GET':
       return render(request, 'Signup.html', {})    

def ApplyLoan(request):
    if request.method == 'GET':
       return render(request, 'ApplyLoan.html', {})

def ApplyLoanAction(request):
    if request.method == 'POST':
        global uname
        with open('model/sk.txt', 'rb') as file:
            sk = pickle.load(file)
        file.close()
        loan_type = request.POST.get('t1', False)
        desc = request.POST.get('t2', False)
        amount = request.POST.get('t3', False)
        emi = request.POST.get('t4', False)
        emi_amount = float(amount.strip()) / float(emi.strip()) 
        today = date.today()
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>EMI No</font></th>'
        output+='<th><font size=3 color=black>EMI Amount</font></th>'
        output+='<th><font size=3 color=black>Digital Signature</font></th></tr>'
        data = ""
        readDetails("upload")
        rows = details.split("\n")
        loan_id = 1
        if len(rows) > 1:
            loan_id = len(rows) + 1
        emi = int(emi)
        for i in range(0, emi):
            msg = str(i+1)+" "+str(emi_amount)
            sig = sk.sign(msg.encode())
            sig = base64.b64encode(sig).decode()
            data += str(loan_id)+"#"+str(today)+"#"+uname+"#"+loan_type+"#"+desc+"#"+amount+"#"+str(i+1)+"#"+str(emi_amount)+"#"+sig+"\n"
            output+='<tr><td><font size=3 color=black>'+str(i+1)+'</font></td>'
            output+='<td><font size=3 color=black>'+str(emi_amount)+'</font></td>'
            output+='<td><font size=3 color=black>'+sig+'</font></td></tr>'
        saveDataBlockChain(data,"upload")
        output += "</table><br/><br/><br/><br/>"        
        context= {'data':output}
        return render(request, 'UserHome.html', context)            

def SignupClicked(request):
    if request.method == 'POST':
        global details
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        contact = request.POST.get('t3', False)
        email = request.POST.get('t4', False)
        address = request.POST.get('t5', False)
        record = 'none'
        readDetails("users")
        if len(details) > 0:
            details = base64.b64decode(details.encode())
            details = details.decode()
        print(details)
        rows = details.split("\n")
        for i in range(len(rows)-1):
            arr = rows[i].split("#")
            if arr[1] == username:
                record = "exists"
                break
        if record == 'none':
            data = username+"#"+password+"#"+contact+"#"+email+"#"+address+"\n"
            data = base64.b64encode(data.encode()).decode()
            saveDataBlockChain(data,"users")
            context= {'data':'Signup process completed and record saved in Blockchain'}
            return render(request, 'Signup.html', context)
        else:
            context= {'data':username+'Username already exists'}
            return render(request, 'Signup.html', context)        

def UserLoginAction(request):
    if request.method == 'POST':
        global uname, details
        page = "UserLogin.html"
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        status = 'none'
        readDetails("users")
        if len(details) > 0:
            details = base64.b64decode(details.encode())
            details = details.decode()
        print(details)
        rows = details.split("\n")
        for i in range(len(rows)-1):
            arr = rows[i].split("#")
            if arr[0] == username and arr[1] == password:
                uname = username
                status = 'success'
                page = "UserHome.html"
                break
        if status == 'success':
            context= {'data':"Welcome "+username}
            return render(request, page, context)
        else:
            context= {'data':'Invalid login details'}
            return render(request, 'Login.html', context)

