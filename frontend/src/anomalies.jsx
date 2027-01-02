import {useNavigate, useParams} from "react-router"
import "./App.css"


async function fetchData(endpoint_id) {
    try {
        const response = await fetch(`http://127.0.0.1:8000/endpoints/${endpoint_id}/anomalies`)
        if (!response.ok) {
            throw new Error("could not fetch anomalie(s)")
        }
        const data = await response.json()
        console.log(data)
        return data
    }
    catch(error) {
        console.error(error)

    }
}


export default function Inspect() {
    const navigate = useNavigate()
    const { id } = useParams()
    const endpoint_id = parseInt(id)
    const anomalies = fetchData(endpoint_id)
    return (
        <div>
            <h1> {endpoint_id}</h1>
            <button onClick={() => navigate("/")}> Go back </button>
        </div>   
    )
}