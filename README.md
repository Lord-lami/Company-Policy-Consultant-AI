# Candidate Pack — Project 1: Company Policy Q\&A Assistant

A RAG text generator that takes the policy of Kestrel Noval Ltd and answers questions using the policy document as its source.

All content is FICTIONAL. Kestrel Nova Ltd is not a real company.

## Models
- Embedding Model: [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- LLM: [gemini-3.5-flash-lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite)

## Design
```
Company-Policy-Consultant-AI/
│
├── app.py
├── extract_policy_sections.py
├── test_app.py
├── requirements.txt
├── .env.example
│
├── policy/
│   ├── 01_annual_leave_policy.md
│   ├── 02_sick_leave_policy.md
|   ├── 03_remote_work_policy.md
|   ├── 04_business_travel_policy.md
|   ├── 05_expense_reimbursement_policy.md
|   ├── 06_it_equipment_and_security_policy.md
|   ├── 07_learning_and_development_policy.md
|   ├── 08_parental_leave_policy.md
|   ├── 09_code_of_conduct_gifts_policy.md
│   └── 10_working_hours_and_overtime_policy.md
│
│
├── test_questions.csv
├── results.csv
│
├── API_CONTRACT.md
├── LICENSE
└── README.md
```
The Embedding Model is [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2).

The project uses Facebook AI Similarity Search to retrieve 4 chunks.

The LLM is set to always return JSON.

When the question cannot be answered with the provided context the LLM puts "The policy documents do not contain information about this." in the answer field.

## Policies 
- [01_annual_leave_policy.md](policies/01_annual_leave_policy.md)

- [02_sick_leave_policy.md](policies/02_sick_leave_policy.md)
- [03_remote_and_hybrid_work_policy.md](policies/03_remote_and_hybrid_work_policy.md)
- [04_business_travel_policy.md](policies/04_business_travel_policy.md)
- [05_expense_reimbursement_policy.md](policies/05_expense_reimbursement_policy.md)
- [06_it_equipment_and_security_policy.md](policies/06_it_equipment_and_security_policy.md)
- [07_learning_and_development_policy.md](policies/07_learning_and_development_policy.md)
- [08_parental_leave_policy.md](policies/08_parental_leave_policy.md)
- [09_code_of_conduct_gifts_policy.md](policies/09_code_of_conduct_gifts_policy.md)
- [10_working_hours_and_overtime_policy.md](policies/10_working_hours_and_overtime_policy.md)

## API Contract
[`API_CONTRACT.md`](API_CONTRACT.md) — the exact request and response format the `POST /ask` endpoint must follow.

- The service listens on [127.0.0.3:8000](127.0.0.3:8000) by default. 8000 is the default port.
- All requests and responses use Content-Type: application/json.
### Paths
- GET /health - Responds with 
```json
{ "status": "ok" }
```
if the service is up and running
- POST /ask - Requests must have a body of this format 
```json
{ "question": {"type": "STRING"} }
```
.
The question string must be between 1-1000 characters. 
It returns response with a JSON content with this schema:
```json
{
    "type": "OBJECT",
    "properties": {
        "question": {
            "type": "STRING"
        },
        "answered": {
            "type": "BOOLEAN"
        },
        "answer": {
            "type": "STRING"
        },
        "citations": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "doc_id": {
                        "type": "STRING"
                    },
                    "section": {
                        "type": "STRING"
                    },
                    "quote": {
                        "type": "STRING"
                    }
                },
                "required": ["doc_id", "section", "quote"]
            }
        }
    },
    "required": ["answered", "answer", "citations"]
}
```

## Setup
Do these steps once before your first use.
- Change directory to Company-Policy-Consultant-AI folder
- Create a `.env` file with these contents
```sh
GEMINI_API_KEY=<your gemini api key>
HF_TOKEN=<your hugging face token(optional)>
PORT=<port number of your choice(optional)>
```

You can use [`.env.example`](.env.example) and fill and/or change the values. After you can rename it to `.env`.

`GEMINI_API_KEY` is required and must be filled.

`HF_TOKEN` and `PORT` are optional.

If your have a `HF_TOKEN` uncomment line 14 and 26 of app.py to login for higher speed download. You can comment it back after one successful run of app.py. Note: `HF_TOKEN` is optional.
- Create a Virtual Environment
```sh
python3 -m venv venv
```
- Activate the Virtual Environment

- - Linux
```sh
source venv/bin/activate
```

- - Windows
```sh
venv/Scripts/activate
```
- Install requirements
```sh
python -m pip install -r requirements.txt
```
## Usage
- Change directory to Company-Policy-Consultant-AI folder
- If not active, activate the Virtual Environment

- - Linux
```sh
source venv/bin/activate
```

- - Windows
```sh
venv/Scripts/activate
```
- Start the Server
```sh
python app.py
```
- Wait for the server to load and show 
```sh
Server Listening on 127.0.0.3:8000
```
- In another terminal window write
```sh
curl -X POST http://127.0.0.3:8000/ask -H "Content-Type: application/json" -d '{"question":"I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit?"}' | python -m json.tool
```

## Test Questions
The assistant is tested on [`test_questions.csv`](test_questions.csv) — 15 questions. Some can be answered from the documents; some cannot. 

Below is how the assistant handles each one.

| ID | Question | Answered | Answer | Citations |
| --- | --- | --- | --- | --- |
| 1 | How many days of annual leave do I get after my probation ends? | TRUE | Full-time employees receive 20 working days of paid annual leave per calendar year after completing probation. | [01\_annual\_leave\_policy.md#3](policies/01_annual_leave_policy.md) |
| 2 | How many unused leave days can I carry over into next year, and when do I have to use them? | TRUE | You can carry over up to 5 unused days into the next calendar year, and these carried-over days must be used by 31 March. | [01\_annual\_leave\_policy.md#5](policies/01_annual_leave_policy.md) |
| 3 | When do I need a medical certificate for sick leave? | TRUE | A medical certificate from a registered medical practitioner is required for any absence of more than 2 consecutive working days. | [02\_sick\_leave\_policy.md#3](policies/02_sick_leave_policy.md) |
| 4 | Which days am I expected to be in the office? | TRUE | Employees in hybrid roles are expected to work from the Lagos office at least 2 days per week, specifically on Tuesday and Thursday, which are designated as anchor days. | [03\_remote\_and\_hybrid\_work\_policy.md#1](policies/03_remote_and_hybrid_work_policy.md) |
| 5 | How far in advance do I need to request an international trip? | TRUE | International travel must be requested at least 21 days before departure. | [04\_business\_travel\_policy.md#2](policies/04_business_travel_policy.md) |
| 6 | What is the deadline for submitting an expense claim? | TRUE | You must submit your claims in the Spendly expense tool within 30 days of the expense. | [05\_expense\_reimbursement\_policy.md#2](policies/05_expense_reimbursement_policy.md) |
| 7 | I lost my work laptop. What should I do? | TRUE | If your device is lost, you must report it to IT Support at it-support@kestrelnova.example within 24 hours so they can remotely lock and wipe it. If the device was stolen, you must also report it to the police and share the report reference with IT. | [06\_it\_equipment\_and\_security\_policy.md#2](policies/06_it_equipment_and_security_policy.md) |
| 8 | What is my yearly budget for training and courses? | TRUE | Each permanent employee has a learning budget of NGN 400,000 per calendar year for courses, certifications, conferences and books. Unused budget does not carry over. | [07\_learning\_and\_development\_policy.md#1](policies/07_learning_and_development_policy.md) |
| 9 | How much paternity leave do I get? | TRUE | Fathers and partners receive 10 working days of paternity leave at full pay, which must be taken within 3 months of the child's birth or adoption and may be taken in up to two blocks. | [08\_parental\_leave\_policy.md#2](policies/08_parental_leave_policy.md) |
| 10 | A supplier sent me a gift worth NGN 25,000. Can I keep it? | TRUE | Gifts above NGN 15,000 must be declared to Compliance within 5 working days. Compliance will then decide whether the gift may be kept, returned, or donated. | [09\_code\_of\_conduct\_gifts\_policy.md#2](policies/09_code_of_conduct_gifts_policy.md) |
| 11 | I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit, and who needs to approve my claim? | TRUE | Yes, staying in a domestic hotel costing NGN 70,000 per night is within the limit of maximum NGN 80,000 per night. The provided context does not contain information about who needs to approve your claim. | [04\_business\_travel\_policy.md#4](policies/04_business_travel_policy.md) |
| 12 | The company paid NGN 300,000 for my certification. If I resign 8 months after finishing it, what do I owe, and what happens to my unused annual leave? | TRUE | Since the company paid more than NGN 200,000 for your certification (NGN 300,000) and you are resigning within 12 months of completing it (8 months), you must repay 50% of the cost, which will be deducted from your final salary where possible. Additionally, when employment ends, any accrued but unused annual leave for the current year is paid out at your basic daily rate in the final salary. | [07\_learning\_and\_development\_policy.md#4](policies/07_learning_and_development_policy.md); [01\_annual\_leave\_policy.md#6](policies/01_annual_leave_policy.md) |
| 13 | What percentage of my salary does the company contribute to my pension? | FALSE | The policy documents do not contain information about this. |  |
| 14 | Can I bring my dog to the office? | FALSE | The policy documents do not contain information about this. |  |
| 15 | What is the vesting schedule for employee stock options? | FALSE | The policy documents do not contain information about this. |  |


## Testing
Note that running the testing script, test_app.py, will wipe the outcome and notes columns in results.csv.
- Change directory to Company-Policy-Consultant-AI folder
- If not active, activate the Virtual Environment

- - Linux
```sh
source venv/bin/activate
```

- - Windows
```sh
venv/Scripts/activate
```
- Run the tests
```sh
python test_app.py
```

### Testing Result Format
The results of testing with [test_questions.csv](test_questions.csv) are in [results.csv](results.csv)

The columns from left-right are: `id`,`question`,`answered`,`answer`,`citations`,`outcome`,`notes`


## Test Summary
|outcome|count|
| --- | --- |
|correct|12|
|correct_refusal|3|
|failures|0|
Detailed results can be seen in [results.csv](results.csv).