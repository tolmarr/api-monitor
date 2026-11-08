import { useState, useEffect } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from "recharts";

function App() {
  // endpoints stores the list of AVAILABLE endpoints
  const [endpoints, setEndpoints] = useState([]);
  // selectedEndpoint stores the id of endpoint the user selects
  // "" means nothing is selected initially
  const [selectedEndpoint, setSelectedEndpoint] = useState("");
  // stores stats returned by FastAPI
  const [stats, setStats] = useState(null);

  const [measurements, setMeasurements] = useState([]);

  // retrieves list of monitored endpoints
  useEffect(() => {
    fetch("http://127.0.0.1:8000/endpoints")
      .then(response => response.json())
      .then(data => setEndpoints(data))
      .catch(error => console.error("Error fetching endpoints:", error));
  }, []);

  useEffect(() => {
    if (selectedEndpoint === "") {
      setStats(null);
      return;
    }

    const fetchStats = () => {
      fetch(`http://127.0.0.1:8000/endpoints/${selectedEndpoint}/stats`)
      .then(response => {
        if (!response.ok) {
          throw new Error(`HTTP error: ${response.status}`);
        }
        return response.json();
      })
      .then(data => setStats(data))
      .catch(error => {
        console.error("Error fetching stats:", error);
        setStats(null);
      });
    };

    fetchStats();
    const interval = setInterval(fetchStats, 60000);
    return () => clearInterval(interval);

  }, [selectedEndpoint]);
  
  useEffect(() => {
    if (selectedEndpoint === "") {
      setMeasurements([]);
      return;
    }

    const fetchMeasurements = () => {
      fetch(`http://127.0.0.1:8000/endpoints/${selectedEndpoint}/measurements`)
      .then(response => response.json())
      .then(data => setMeasurements(data))
      .catch(error => console.error("Error fetching measurements:", error));
  };
  
  fetchMeasurements();
  const interval = setInterval(fetchMeasurements, 60000);
  return () => clearInterval(interval);

},[selectedEndpoint]);


  // we go through each element in measurements and add 'time'
  const chartData = [...measurements]
  .reverse()
  .map(measurement => ({
    ...measurement,
    time: measurement.timestamp.slice(11, 16)
  }));

  return (
    <div>
      <h1>API Monitoring Dashboard</h1>

      <h2>Monitored Endpoints</h2>

      <select
        value={selectedEndpoint}
        // onChange runs when user changes dropdown selection
        // event contains info on what happend
        // event.target refers to dropdown element
        // event.target.value retrives the selected options value
        // setSelectedEndpoint saves that value in React's state
        onChange={(event) => setSelectedEndpoint(event.target.value)}
      >
        
        <option value="">Select an endpoint</option>

        {endpoints.map(endpoint => (
          <option key={endpoint.endpoint_id} value={endpoint.endpoint_id}>
            {endpoint.url}  
          </option>
        ))}
      </select>

      <p>Selected endpoint ID: {selectedEndpoint}</p>
      {stats && (
        <div>
          <h2>Endpoint Statistics</h2>

          <p>Average Response Time: {stats.average_response} ms</p>
          <p>Total Checks: {stats.total_checks}</p>
          <p>Successful Checks: {stats.successful_checks}</p>
          <p>Success Rate: {stats.success_rate}%</p>
        </div>
      )}

      {selectedEndpoint && (
        <div>
          <h2>Recent Measurements</h2>

          {measurements.map(measurement => (
            <p key={measurement.measurement_id}>
              {measurement.timestamp}: {measurement.response_ms} ms
            </p>
          ))}
        </div>
      )}

      {selectedEndpoint && (
        <div>
          <h2>Response Time History</h2>

          <div style={{ width: "100%", height: 300 }}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="time" />
                <YAxis />
                <Tooltip />
                <Line dataKey="response_ms" stroke="#2563eb" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
)}
    </div>
  );
}

export default App;