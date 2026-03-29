import json,os
import pandas as pd
import requests
import json, os
import requests
import asyncio
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import threading
import time
thread_local = threading.local()


def get_session():
    thread_id = threading.get_ident()

 
    if hasattr(thread_local, "session"):
  
        return thread_local.session

    
    for i in range(3):  # retry
        try:
            session = requests.Session()

   

            session.get(
                "https://reps.sanidad.gob.es/reps-web/inicio.htm",
                timeout=10
            )


            thread_local.session = session
            break

        except Exception as e:
            print(f"[Thread {thread_id}] ❌ Failed attempt {i+1}: {e}")
            time.sleep(2)

    else:
        print(f"[Thread {thread_id}] 💥 Session init failed after retries")
        raise Exception("Session init failed")

    return thread_local.session


def netcall(item):
    session = get_session() 
    author_code=item["code"]
    profidno = str(item["prov"]).zfill(2)
    url = "https://reps.sanidad.gob.es/reps-web/repsProfesionalesController/retrieveProfesionalInfoJson.json"



    payload = {
        "profesionalId": author_code
    }

    headers = {
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Origin": "https://reps.sanidad.gob.es",
        "Referer": "https://reps.sanidad.gob.es/reps-web/inicio.htm",
        "User-Agent": "Mozilla/5.0",
        "X-Requested-With": "XMLHttpRequest"
    }


    response = session.post(url, data=payload, headers=headers)

   

    try:
        json_data = response.json()  

      
        data = json_data.get("prfsnalInfo")



        result_schema = {
            "pk":None,
            "province": None,

            "personal_info": {
                "first_name": None,
                "last_name": None,
                "second_surname": None
            },

            "academic": [
                {
                    "type": None,
                    "title": None,
                    "date": None
                }
            ],

            "professional_status": [
                {
                    "category": None,
                    "function": None,
                    "affiliations": [
                        {
                            "center_name": None,
                            "municipality":None
                        }
                    ]
                }   
            ]
        }

        TABLE_LABELS = {
                    "tituloUnivPrfsnalList": "University Degree",
                    "homoUnivTitPrfsnalsList": "University Degree (Homologated)",
                    "tituloUnivRecoPrfsnalList": "University Degree (Recognized)",
                    "tituloEspecialidadPrfsnalList": "Specialization",
                    "tituloEspRecoPrfsnalList": "Specialization (Recognized)",
                    "homoEspTitPrfsnalsList": "Specialization (Homologated)",
                    "tituloFpPrfsnalList": "Vocational Training"
          }
        

# ===================================================
        if data:
          result_schema["pk"]=author_code
          result_schema["province"]=profidno
    
# ===================================================

# ===================================================
# personal_info
# ===================================================
        if data:
            result_schema["personal_info"]["first_name"] = data.get("nombreProfesional")
            result_schema["personal_info"]["last_name"] = data.get("apellido1Profesional")
            result_schema["personal_info"]["second_surname"] = data.get("apellido2Profesional")



# ====================================================
# professional_status
# ====================================================

        if data:
            situaciones = data.get("situacionPrfsnalList", [])

            professional_status = []

            for situacion in situaciones:
                status = {
                    "category": None,
                    "function": None,
                    "affiliations": []
                }

        
                categoria = situacion.get("categoriaPrfsnal")
                if categoria:
                    status["category"] = categoria.get("descCategoria")

               
                funcion = situacion.get("funcionPrfsnal")
                if funcion:
                    status["function"] = funcion.get("descripcionFuncion")

             
                centros = situacion.get("repsCentrosList", [])
                for centro in centros:
                    status["affiliations"].append({
                        "center_name": centro.get("nombreCentro"),
                         "municipality": centro.get("descMunicipio") 
                            or (centro.get("municipio") or {}).get("descMunicipio")
                    })

                professional_status.append(status)

            result_schema["professional_status"] = professional_status


# ======================================================
# academic
# ======================================================


        academic_list = []

        if data:
                for key, label in TABLE_LABELS.items():
                    table_data = data.get(key, [])

                    if table_data:
                        for item in table_data:
                            title = (
                                (item.get("tituloUnivesitario") or {}).get("denominacionTituloUniv") or
                                (item.get("especialidad") or {}).get("denominacionEspecialidad") or
                                (item.get("tituloFpDto") or {}).get("denominacionTituloFp")
                            )

                            raw_date = (
                                item.get("fechaObtencionTituloUniv") or
                                item.get("fechaHomologacion") or
                                item.get("fechaReconocimientoTituloUniv") or
                                item.get("fechaObtencionEspecialidad") or
                                item.get("fechaReconocimientoEspecialidad") or
                                item.get("fechaObtencionTituloNoUniv")
                            )

                            formatted_date = None
                            if raw_date:
                                try:
                                    # handle timestamps or ISO formats
                                    dt = datetime.fromtimestamp(raw_date / 1000) if isinstance(raw_date, (int, float)) else datetime.fromisoformat(raw_date)
                                    formatted_date = dt.strftime("%d/%m/%Y")
                                except:
                                    pass

                            academic_list.append({
                                "type": label,
                                "title": title,
                                "date": formatted_date
                            })

        
        if academic_list:
                result_schema["academic"] = academic_list

        return result_schema
    


    except Exception:
        print("Raw Response:")
        print(response.text)
        return None







def save_batch_chunck(results, base_filename="final_chunk", chunk_size=20000):
    """
    Saves results into multiple JSON files.
    Each file will have max `chunk_size` records.
    """

  
    existing_files = [
        f for f in os.listdir()
        if f.startswith(base_filename) and f.endswith(".json")
    ]

    if not existing_files:
        current_chunk = 1
        current_data = []
    else:
       
        chunk_numbers = [
            int(f.replace(base_filename + "_", "").replace(".json", ""))
            for f in existing_files
        ]
        current_chunk = max(chunk_numbers)

        filename = f"{base_filename}_{current_chunk}.json"

        with open(filename, "r", encoding="utf-8") as f:
            try:
                current_data = json.load(f)
            except:
                current_data = []

    for item in results:
        current_data.append(item)

     
        if len(current_data) >= chunk_size:
            filename = f"{base_filename}_{current_chunk}.json"

            with open(filename, "w", encoding="utf-8") as f:
                json.dump(current_data, f, ensure_ascii=False, indent=2)

            print(f"✅ Saved {filename} with {len(current_data)} records")

         
            current_chunk += 1
            current_data = []

   
    if current_data:
        filename = f"{base_filename}_{current_chunk}.json"

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(current_data, f, ensure_ascii=False, indent=2)




def save_batch(results, filename="final.json"):
    
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            try:
                existing = json.load(f)
            except:
                existing = []
    else:
        existing = []

    
    existing.extend(results)

   
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(existing, f, ensure_ascii=False, indent=2)



async def run_parallel(all_codes):
    loop = asyncio.get_event_loop()

    batch_size = 20
    total_items = len(all_codes)
    total_batches = (total_items + batch_size - 1) // batch_size

  
    executor = ThreadPoolExecutor(max_workers=10)

    for i in range(0, len(all_codes), batch_size):
        batch = all_codes[i:i+batch_size]
        current_batch = i // batch_size + 1
        processed = min(i + batch_size, total_items)
        remaining = total_items - processed

        print(
            f"Batch {current_batch}/{total_batches} | "
            f"Items: {processed}/{total_items} | "
            f"Remaining: {remaining}"
        )

        tasks = [
            loop.run_in_executor(executor, netcall, item)
            for item in batch
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        results = [r for r in results if isinstance(r, dict)]

        save_batch_chunck(results)

# =========================
# LOAD DATA
# =========================
df = pd.read_json("input_data/someprov-5_author_id.json")
df = df.explode("codes").dropna(subset=["codes"])
# keep only needed columns

df = df[["codes", "prov"]].rename(columns={"codes": "code"})
print(df["code"].dtype)
df["prov_count"] = df.groupby("prov")["prov"].transform("count")
df = df.reset_index(drop=True)
df.to_csv("someprov-5_codes_with_prov.csv", index=False)

# idx = df.index[df["code"] == "14656740"][0]
# df = df.loc[idx+1:]

all_codes = df[["code", "prov"]].to_dict("records")
print(len(all_codes))

# =========================
# RUN
# =========================
asyncio.run(run_parallel(all_codes))

