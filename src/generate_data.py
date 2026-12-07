import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import DATA_RAW_DIR

DOCUMENTS = [
    {
        "doc_id": "doc_mfs_limits",
        "title": "BanglaPay MFS Transaction Limits & Fee Policy 2026",
        "domain": "Fintech / MFS",
        "content": """
        --- PAGE 1 | CONFIDENTIAL INTERNAL POLICY | REF: BP-2026-09 ---
        BanglaPay Digital Wallet — লেনদেনের সীমা এবং চার্জ নীতিমালা (২০২৬)
        
        ১. ক্যাশ-ইন (Cash-In) লিমিট:\u200b
        একজন সাধারণ গ্রাহক এজেন্ট পয়েন্ট থেকে দৈনিক সর্বোচ্চ ৩০,০০০ টাকা (BDT 30,000) এবং মাসিক সর্বোচ্চ ২,০০,০০০ টাকা ক্যাশ-ইন করতে পারবেন। প্রতিদিন সর্বোচ্চ ৫ বার ক্যাশ-ইন করা যাবে। এজেন্ট থেকে ক্যাশ-ইন সম্পূর্ণ ফ্রি (0% charge)।
        
        ২. ক্যাশ-আউট (Cash-Out) চার্জ ও সীমা:
        - অ্যাপ (App) থেকে প্রিয় এজেন্ট (Priyo Agent) নম্বরে ক্যাশ-আউট চার্জ হাজারে ১৪.৯০ টাকা (1.49%)। তবে মাসে সর্বোচ্চ ২৫,০০০ টাকা পর্যন্ত এই রেট প্রযোজ্য। ২৫,০০০ টাকার বেশি হলে হাজারে ১৮.৫০ টাকা (1.85%) চার্জ কাটবে।
        - USSD (*247#) ব্যবহার করে ক্যাশ-আউট করলে সব ক্ষেত্রে হাজারে ১৮.৫০ টাকা চার্জ প্রযোজ্য হবে।
        - দৈনিক ক্যাশ-আউট লিমিট: সর্বোচ্চ ২৫,০০০ টাকা (সর্বোচ্চ ৩ বার)। মাসিক লিমিট: ১,৫০,০০০ টাকা।
        
        [OCR ARTIFACT: 8842-XX // DO NOT DISTRIBUTE // PAGE 1 OF 2]
        
        ৩. সেন্ড মানি (Send Money / P2P Transfer):
        প্রতি মাসে প্রথম ৫টি প্রিয় নম্বরে (Priyo Numbers) মোট ৫০,০০০ টাকা পর্যন্ত সেন্ড মানি একদম ফ্রি। ৫০,০০০ টাকার পর প্রতি লেনদেনে ৫ টাকা (BDT 5) ফ্ল্যাট চার্জ প্রযোজ্য। প্রিয় নম্বর ব্যতীত অন্য নম্বরে ১০০ টাকার বেশি সেন্ড মানি করলে ৫ টাকা চার্জ লাগবে। ১০০ টাকা বা তার নিচে Send Money ফ্রি।
        
        Note for Support Team (Banglish): Customer jodi KYC verified na hoy (unverified account), tahole tar daily transaction limit matro 5,000 BDT ebong cash-out bondho thakbe jotokkhon na NID selfie verification complete hoy.
        """
    },
    {
        "doc_id": "doc_telecom_roaming",
        "title": "GrameenNet International Roaming & Data Pack Rules",
        "domain": "Telecom",
        "content": """
        === HEADER: GRAMEENNET TELECOM BANGLADESH | TARIFF GUIDE ===
        আন্তর্জাতিক রোমিং (International Roaming) এবং ইন্টারনেট প্যাক শর্তাবলি
        
        Activation Requirements (চালু করার নিয়মাবলি):
        রোমিং সুবিধা চালু করতে গ্রাহকের অবশ্যই একটি বৈধ আন্তর্জাতিক ক্রেডিট কার্ড (Dual-Currency Credit Card with Passport Endorsement) থাকতে হবে। ন্যূনতম ১০ মার্কিন ডলার (USD 10) সিকিউরিটি ডিপোজিট জমা দিতে হবে। প্রিপেইড (Prepaid) এবং পোস্টপেইড (Postpaid) উভয় গ্রাহকই MyGrameenNet অ্যাপ থেকে রোমিং অ্যাক্টিভেট করতে পারবেন।
        
        Middle East & India Roaming Combo Pack:
        - সৌদি আরব, সংযুক্ত আরব আমিরাত (UAE), কাতার এবং ভারতের জন্য ৭ দিনের রোমিং কম্বো প্যাকের মূল্য ৯৯৯ টাকা (VAT, SD ও SC সহ)।
        - এই প্যাকে থাকছে: ৩ জিবি (3 GB) হাই-স্পিড রোমিং ডাটা, ৩০ মিনিট ইনকামিং/আউটগোয়িং কল (বাংলাদেশে ও লোকাল নম্বরে), এবং ২০টি SMS।
        - ডাটা শেষ হয়ে গেলে (Pay-As-You-Go) বিল শক এড়াতে স্বয়ংক্রিয়ভাবে ইন্টারনেট বন্ধ হয়ে যাবে। পুনরায় ডাটা ব্যবহার করতে *121*505# ডায়াল করে বুস্টার প্যাক কিনতে হবে।
        
        ### NOISE_LINE_00912_UTF8_ERR ###
        Refund & Cancellation Policy:
        ফ্লাইট বাতিল হলে বা ভ্রমণ না করলে প্যাক কেনার ২৪ ঘণ্টার মধ্যে কাস্টমার কেয়ারে (121) যোগাযোগ করে অব্যবহৃত প্যাকের রিফান্ড অনুরোধ করা যাবে। আংশিক ব্যবহৃত প্যাকের ক্ষেত্রে কোনো রিফান্ড প্রযোজ্য নয়।
        """
    },
    {
        "doc_id": "doc_ecommerce_return",
        "title": "DeshiMart Marketplace Return, Refund & EMI Policy",
        "domain": "E-Commerce",
        "content": """
        DeshiMart Seller & Buyer Policy Handbook — রিটার্ন ও রিফান্ড নীতিমালা
        
        ১. পণ্য ফেরত দেওয়ার সময়সীমা (Return Window):
        ডেলিভারি পাওয়ার পর থেকে ৭ দিনের (7 Calendar Days) মধ্যে গ্রাহক রিটার্ন রিকোয়েস্ট করতে পারবেন। তবে পচনশীল খাবার (Perishable groceries), অন্তর্বাস (Innerwear), এবং পারফিউম বা কসমেটিক্সের সিল খোলা থাকলে তা ফেরতযোগ্য নয় (Non-returnable)।
        
        ২. রিফান্ড প্রসেসিং টাইম (Refund Timeline):
        পণ্যটি আমাদের ওয়্যারহাউসে পৌঁছানোর পর কোয়ালিটি চেক (QC) সম্পন্ন হতে ২ থেকে ৩ কার্যদিবস (Working Days) সময় লাগে। QC পাস হলে নিচের সময় অনুযায়ী টাকা ফেরত দেওয়া হয়:
        - BanglaPay / bKash / Nagad: ২ থেকে ৩ কার্যদিবস।
        - Debit / Credit Card: ৭ থেকে ১০ কার্যদিবস (ব্যাংক প্রসেসিংয়ের ওপর নির্ভরশীল)।
        - Cash on Delivery (COD) অর্ডারের রিফান্ড সরাসরি গ্রাহকের BanglaPay ওয়ালেট বা ব্যাংক অ্যাকাউন্টে পাঠানো হয়।
        
        ৩. ০% ইএমআই (0% EMI Facility):
        ন্যূনতম ৫,০০০ টাকা বা তার বেশি মূল্যের ইলেকট্রনিক্স ও হোম অ্যাপ্লায়েন্স পণ্যে ২৪টি পার্টনার ব্যাংকের ক্রেডিট কার্ডে ৩, ৬, ৯ এবং ১২ মাসের ০% EMI সুবিধা পাওয়া যাবে। ডেবিট কার্ডে EMI প্রযোজ্য নয়।
        
        Support Escalation (Banglish): Jodi delivery man product open korte na dey (Open-box delivery allowed na thakle), customer ke unboxing video record korte bolben. Video proof chara broken/damaged item er claim reject hote pare.
        """
    },
    {
        "doc_id": "doc_hr_leave_policy",
        "title": "TechBD Software Ltd. Employee Leave & Remote Work Policy",
        "domain": "Corporate HR",
        "content": """
        TECHBD SOFTWARE LTD — HUMAN RESOURCES MANUAL (REVISED JAN 2026)
        কর্মীদের ছুটি এবং রিমোট ওয়ার্ক নীতিমালা
        
        Annual & Casual Leave (বার্ষিক ও নৈমিত্তিক ছুটি):
        - স্থায়ী কর্মীরা (Confirmed Employees) বছরে ১৪ দিন বার্ষিক ছুটি (Annual Leave) এবং ১০ দিন নৈমিত্তিক ছুটি (Casual Leave) পাবেন।
        - নৈমিত্তিক ছুটি একটানা ৩ দিনের বেশি নেওয়া যাবে না এবং এটি পরবর্তী বছরের সাথে যুক্ত (Carry forward) হবে না।
        - বার্ষিক ছুটি সর্বোচ্চ ৩০ দিন পর্যন্ত জমা (Carry forward) রাখা যাবে।
        
        Sick Leave & Medical Documentation (অসুস্থতাজনিত ছুটি):
        বছরে ১৪ দিন সবেতন চিকিৎসা ছুটি (Paid Sick Leave) বরাদ্দ রয়েছে। একটানা ২ দিনের বেশি অসুস্থতাজনিত ছুটি নিলে রেজিস্টার্ড চিকিৎসকের প্রেসক্রিপশন বা মেডিকেল সার্টিফিকেট HR পোর্টালে আপলোড করা বাধ্যতামূলক।
        
        Hybrid & Remote Work Rules:
        সপ্তাহে ৩ দিন (রবিবার, মঙ্গলবার ও বৃহস্পতিবার) গুলশান অফিসে উপস্থিত থাকা বাধ্যতামূলক (Mandatory Office Days)। সোমবার ও বুধবার কর্মীরা বাসা থেকে (Work From Home) কাজ করতে পারবেন, তবে সকাল ১০:০০ টার মধ্যে Slack-এ স্ট্যান্ডআপ আপডেট দিতে হবে।
        """
    },
    {
        "doc_id": "doc_agri_loan",
        "title": "KrishiBank Digital Micro-Loan & Solar Irrigation Scheme",
        "domain": "Agri-Fintech",
        "content": """
        কৃষিব্যাংক ডিজিটাল ক্ষুদ্রঋণ ও সোলার সেচ প্রকল্প নির্দেশিকা
        
        ঋণের পরিমাণ ও সুদের হার (Loan Amount & Interest Rate):
        প্রান্তিক কৃষকরা কোনো জামানত ছাড়াই (Collateral-free) ২০,০০০ টাকা থেকে সর্বোচ্চ ২,০০,০০০ টাকা পর্যন্ত ডিজিটাল কৃষি ঋণ নিতে পারবেন। বার্ষিক সুদের হার মাত্র ৪% (সরল সুদ / Simple Interest), যা বাংলাদেশ ব্যাংকের পুনঃঅর্থায়ন স্কিমের আওতায় ভর্তুকিপ্রাপ্ত।
        
        আবেদনের যোগ্যতা (Eligibility Criteria):
        ১. আবেদনকারীর বয়স ২১ থেকে ৬০ বছরের মধ্যে হতে হবে।
        ২. স্মার্ট জাতীয় পরিচয়পত্র (Smart NID) এবং কৃষি সম্প্রসারণ অধিদপ্তর কর্তৃক প্রদত্ত কৃষক কার্ড (Krishok Card) থাকতে হবে।
        ৩. পূর্ববর্তী কোনো ব্যাংক বা এনজিওতে খেলাপি ঋণ (NPL / Default) থাকা যাবে না।
        
        পরিশোধের সময়সূচী (Repayment Schedule):
        ফসল তোলার মৌসুম অনুযায়ী (Harvest-aligned repayment) ৬ মাস বা ১২ মাস মেয়াদে কিস্তি পরিশোধ করা যাবে। নির্ধারিত সময়ের আগে ঋণ পরিশোধ করলে কোনো Early Settlement Fee কাটা হবে না।
        """
    }
]


def main() -> None:
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    for doc in DOCUMENTS:
        file_path = DATA_RAW_DIR / f"{doc['doc_id']}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
    print(f"Generated {len(DOCUMENTS)} noisy bilingual documents in {DATA_RAW_DIR}")


if __name__ == "__main__":
    main()
