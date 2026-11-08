# this agent will take the data from /predict and based on that it check the most fussible time to user ride mostly it tell only futer time.
# example if he want to book at 10 pm it will chcek two our back of 10 means 8 ,8:30 9:00, 9:30 in this and 1 hr after actual time

from langchain_google_genai import GoogleGenerativeAI
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from datetime import datetime, timedelta
import requests
from src.api.routes.raides import RideBookingRequest as ride, prediction_store
llm = GoogleGenerativeAI(
    model = "gemini-3.5-flash-lite"
)


class Prediction_time_booking(TypedDict):
    prediction_id : str
    prediction_list : list[any]
    accept : str
    recheck : str
    index: int
    time: str
    predction_list_from_ride: list[any]


def Check_actual_prediction(state: Prediction_time_booking):
    predict=state["prediction_id"]
    predction_list_from_ride=state["predction_list_from_ride"]
    promt= f"""
        Here this the predtion {predict} of our ml based on 5 simulation drivers. and check the ptredction id was prsent in predction_list_from_ride {predction_list_from_ride}
        now you shpould check that if the precentage of acceptance if more than 70.
        and genrate the outpy as  yes or not
     """
    repose=llm.invoke(promt)
    if repose == "yes":
        return "accept"
    return "past-future-check"

def accept(state: Prediction_time_booking):
    promot =  f"""
      tell some thing to user booking time is good acceptance chances is high
    
    """
    response=llm.invoke(promot)
    return {"accept": response}
def low_accuray(state: Prediction_time_booking):
    predict_id = state["prediction_id"]
    time=predict_id["pickup_hour"]
    
    if index == 0:
        time =  time - timedelta(minutes=10)
    elif index == 1:
        time =  time - timedelta(minutes=30)
    elif index == 2:
        time =  time - timedelta(minutes=60)
    elif index == 3:
        time =  time - timedelta(minutes=90)
    elif index == 4:
        time =  time + timedelta(minutes=30)
    else:
        time =  time + timedelta(minutes=60)
    url1= "http://127.0.0.1:8000/rides/book"
    # The booking payload dictionary
    payload = {
        "prediction_id": f"predict_id"
    }
    # Send the POST request
    response = requests.post(url1, json=payload)
    booking_id=response["booking_id"]
    url2 = f"http://127.0.0.1:8000/rides/booking/{booking_id}"

# Make the GET request
    response = requests.get(url2)
    index  = state["index"]
    url = "http://127.0.0.1:8000/rides/predict"
    
        # Define the JSON payload as a Python dictionary
    payload = {
        "from_location": str(response["ride_details"]["from_location"]),
        "to_location": str(response["ride_details"]["to_location"]),
        "distance_km": int(response["ride_details"]["distance_km"]),
        "fare_amount": int(response["ride_details"]["fare_amount"]),
        "estimated_duration_min": int(response["ride_details"]["estimated_duration_min"]),
        "vehicle_type": str(response["ride_details"]["vehicle_type"]),
        "pickup_hour": time,
        "pickup_day_of_week": 6,
        "pickup_latitude": float(response["ride_details"]["pickup_latitude"]),
        "pickup_longitude": float(response["ride_details"]["pickup_longitude"])
    }

    # The headers required by your API
    headers = {
        "accept": "*/*"
    }

    # Make the POST request (using the 'json=' parameter handles Content-Type automatically)
    response = requests.post(url, json=payload, headers=headers)
    promot = f"""  you need use the same data in predection don't change location any other values
                    only you need change the time as hours before and like every 30 mims back upto two hours back
                    and 1 hour future from his actual time  like 30 mins 
                    predict_data {predict_id}, use time : {time}, response
                """
   

    
    llm.invoke(promot)
    prediction_list=state["prediction_list"]
    prediction_list.append(response)
    if state["index"] == 5:
        return "final"
    
    return {
        "index": state["index"] + 1,
        "prediction_list": prediction_list

    }
def final(state: Prediction_time_booking):
    prediction_list=state["prediction_list"]
    actual_predict=state["prediction_id"]
    prmoto=f"""
    analyse the both actual_predict and prediction list repsoe which have i high accuracy rate suggest to user at this time if you book ride it have high chance

        prediction_list= {prediction_list} actual_predict={actual_predict} if len of prediction_list list is zero the give actual_predict
        and sweet line for user single short line complememt
        """
    resposne=llm.invoke(prmoto)
    return f"{
        state["accept"] : {resposne},
        }"

graph = StateGraph(Prediction_time_booking)
graph.add_node("strat" ,Check_actual_prediction)
graph.add_node("accept", accept)
graph.add_node("past-future-check" ,low_accuray)
graph.add_node("final",final)
graph.add_edge(START, "start")
graph.add_conditional_edges({
    Check_actual_prediction,{
        "acceptance": "accept",
        "reject" : "past-future-check"
    }
})
graph.add_edge("accept",END)
graph.add_edge("past-future-check","final")
graph.add_edge("final", END)
app=graph.compile()
predction_data_from_predict=ride["prediction_id"]
predction_list_from_ride=prediction_store
app.invoke({
    "prediction_id": predction_data_from_predict,
    "prediction_list_from_ride": predction_list_from_ride

})



    


    
    

