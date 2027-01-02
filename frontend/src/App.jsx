import { useState, useEffect } from "react";
import {Routes, Route, useNavigate} from "react-router"
import "./App.css";
import Inspect from "./anomalies";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from "recharts";

function Home() {
  // endpoints stores the list of AVAILABLE endpoints
  const [endpoints, setEndpoints] = useState([]);
  // selectedEndpoint stores the id of endpoint the user selects
  // "" means nothing is selected initially
  const [selectedEndpoint, setSelectedEndpoint] = useState("");
  // stores stats returned by FastAPI
  const [stats, setStats] = useState(null);

  const [measurements, setMeasurements] = useState([]);

  const [showMeasurements, setShowMeasurements] = useState(false);

  const [newEndpoint, setNewEndpoint] = useState("");

  const [formMessage, setFormMessage] = useState("");

  const [formStatus, setFormStatus] = useState("");

  const [showConfirmation, setShowConfirmation] = useState(false);

  const [inactiveEndpoints, setInactiveEndpoints] = useState([]);

  const [uptime, setUptime] = useState(null);

  const [dates, setDates] = useState([]);

  const [showDates, setShowDates] = useState(false);

  const [historicalMeasurements, setHistoricalMeasurements] = useState([]);

  const [selectedDate, setSelectedDate] = useState("");

  const [timeRange, setTimeRange] = useState("1 hour");

  const navigate = useNavigate()

  // retrieves list of monitored endpoints
  useEffect(() => {
    const fetchEndpoints = () => {
      fetch("http://127.0.0.1:8000/endpoints")
        .then(response => {
          if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`);
          }
          return response.json();
        })
        .then(data => setEndpoints(data))
        .catch(error => console.error("Error fetching endpoints:", error));
    };

    fetchEndpoints();
    const interval = setInterval(fetchEndpoints, 60000);
    return () => clearInterval(interval);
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

  }, [selectedEndpoint]);

  useEffect(() => {
    if (selectedEndpoint === "") {
      setDates([]);
      return;
    }

    const fetchDates= () => {
      fetch(`http://127.0.0.1:8000/endpoints/${selectedEndpoint}/dates`)
        .then(response => response.json())
        .then(data => setDates(data))
        .catch(error => console.error("Error fetching dates:", error));
    };

    fetchDates();
    const interval = setInterval(fetchDates, 60000);

    return () => clearInterval(interval);

  }, [selectedEndpoint]);

  useEffect(() => {
    const fetchInactiveEndpoints = () => {
      fetch("http://127.0.0.1:8000/endpoints/inactive")
        .then(response => {
          if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`);
          }
          return response.json();
        })
        .then(data => setInactiveEndpoints(data))
        .catch(error => {
          console.error("Error fetching inactive endpoints:", error);
        });
    };

    fetchInactiveEndpoints();
  }, []);

  const addEndpoint = () => {
    setFormMessage("");
    setFormStatus("");

    if (newEndpoint.trim() === "") {
      setFormMessage("Please enter a URL.");
      setFormStatus("error");
      return;
    }

    const endpointExists = endpoints.some(endpoint => {
      return newEndpoint.trim() === endpoint.url;
    });

    if (endpointExists) {
      setFormMessage("This endpoint is already being monitored.");
      setFormStatus("error");
      return;
    }

    const inactiveEndpointExists = inactiveEndpoints.some(inactiveEndpoint => {
      return newEndpoint.trim() === inactiveEndpoint.url;
    });

    if (inactiveEndpointExists) {
      setFormMessage("This endpoint is already registered. You can reactivate it from Inactive Endpoints.");
      setFormStatus("error");
      return;
    }

    fetch("http://127.0.0.1:8000/endpoints", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ url: newEndpoint })
    })
      .then(response => {
        if (!response.ok) {
          throw new Error(`HTTP error: ${response.status}`);
        }
        return response.json();
      })
      .then(data => {
        console.log("Endpoint added:", data);
        setNewEndpoint("");

        return fetch("http://127.0.0.1:8000/endpoints");
      })
      .then(response => {
        if (!response.ok) {
          throw new Error(`HTTP error: ${response.status}`);
        }
        return response.json();
      })
      .then(data => {
        setEndpoints(data);
        setFormMessage("Endpoint added successfully.");
        setFormStatus("success");
      })
      .catch(error => {
        console.error("Error adding endpoint:", error);
        setFormMessage("Failed to add endpoint. Please check the URL.");
        setFormStatus("error");
      });
  };

  const confirmDeactivation = () => {
  setShowConfirmation(false);
  deactivateSelectedEndpoint();
  };

  const deactivateSelectedEndpoint= () => {
    fetch(`http://127.0.0.1:8000/endpoints/${selectedEndpoint}`, {
      method: "PATCH"
    })
    .then(response => {
      if(!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
      }

      return response.json();
    })

    .then(data => {
      console.log(data.message);

      setSelectedEndpoint("");
      setStats(null);
      setMeasurements([]);

      // promise all lets you make multiple requests at the same time and waits until both requests finish
      return Promise.all([
        fetch("http://127.0.0.1:8000/endpoints"),
        fetch("http://127.0.0.1:8000/endpoints/inactive")
      ]);
    })
    .then(async ([activeResponse, inactiveResponse]) => {
      if (!activeResponse.ok || !inactiveResponse.ok) {
        throw new Error("Failed to refresh endpoint lists");
      }

      const activeData = await activeResponse.json();
      const inactiveData = await inactiveResponse.json();

      setEndpoints(activeData);
      setInactiveEndpoints(inactiveData);
    })
    .catch(error => {
      console.error("Error deactivating endpoint:", error);
    });
  };

 const reactivateEndpoint = (endpointId) => {
  fetch(`http://127.0.0.1:8000/endpoints/${endpointId}/reactivate`, {
    method: "PATCH"
  })
    .then(response => {
      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
      }

      return response.json();
    })
    .then(data => {
      console.log(data.message);

      return Promise.all([
        fetch("http://127.0.0.1:8000/endpoints"),
        fetch("http://127.0.0.1:8000/endpoints/inactive")
      ]);
    })
    .then(async ([activeResponse, inactiveResponse]) => {
      if (!activeResponse.ok || !inactiveResponse.ok) {
        throw new Error("Failed to refresh endpoint lists");
      }

      const activeData = await activeResponse.json();
      const inactiveData = await inactiveResponse.json();

      setEndpoints(activeData);
      setInactiveEndpoints(inactiveData);
    })
    .catch(error => {
      console.error("Error reactivating endpoint:", error);
    });
  };

  useEffect(() => {
    if (!selectedEndpoint) {
      setUptime(null);
      return;
    }

    const fetchUptime = () => {
      fetch(`http://127.0.0.1:8000/endpoints/${selectedEndpoint}/uptime`)
        .then(response => {
          if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`);
          }

          return response.json();
        })
        .then(data => setUptime(data))
        .catch(error => {
          console.error("Error fetching uptime:", error);
        });
    };

    fetchUptime();

    const interval = setInterval(fetchUptime, 60000);

    return () => clearInterval(interval);

  }, [selectedEndpoint]);
  

  
  const latestMeasurement = measurements[0];
  const lastChecked = latestMeasurement
  ? new Date(
      latestMeasurement.timestamp.replace(" ", "T") + "Z"
    ).toLocaleString()
  : "No checks yet";

  let endpointStatus = "UNKNOWN";

  if (latestMeasurement) {
    if (latestMeasurement.error_type) {
      endpointStatus = "DOWN";
    } else if (
      latestMeasurement.status_code >= 200 &&
      latestMeasurement.status_code < 300
    ) {
      endpointStatus = "UP";
    } else if (latestMeasurement.status_code >= 500) {
      endpointStatus = "DOWN";
    } else {
      endpointStatus = "HTTP ERROR";
    }
  }

  // we go through each element in measurements and add 'time'
  const chartData = [...measurements]
  .reverse()
  .map(measurement => ({
    ...measurement,
    time: measurement.timestamp.slice(11, 16)
  }));

  return (
    <div className = "dashboard">
      <header className = "dashboard-content">
        <div>
          <h1>API Monitor</h1>
          <p>Monitor your endpoints and track their performance.</p>
        </div>
      </header>

      <main className="dashboard-content">
        <h2>Overview</h2>

      <div className="add-endpoint">
        <h3>Add New Endpoint</h3>

        <input
          type="url"
          placeholder="https://api.example.com"
          value={newEndpoint}
          onChange={(event) => setNewEndpoint(event.target.value)}
        />

        <button onClick={addEndpoint}>
          Add Endpoint
        </button>

        {formMessage && (
          <p className={`form-message ${formStatus}`}>
            {formMessage}
          </p>
        )}
      </div>
      
      {/*Select an endpoint*/}
      <div className="endpoint-selector">
        <label htmlFor="endpoint">Monitored Endpoint</label>

        
          <h2>Endpoints</h2>
          {endpoints.map((endpoint) => (
            <button className="endpoint-list" onClick={() => setSelectedEndpoint(endpoint.endpoint_id)}>
                {endpoint.url}
            </button>
          ))}
        

        
        
        {/*Deactivate endpoint button*/}
        {selectedEndpoint && (
          <button 
            className = "deactivate-button"
            onClick = {() => setShowConfirmation(true)}
          >
            Deactivate Endpoint
          </button>
        )}

        {/*Confirmation to deactivate endpoint*/}
        {showConfirmation && (
          <div className="confirmation-overlay">
            <div className="confirm-deactivation">
              <p>Are you sure you want to deactivate this endpoint?</p>

              <button className = "yes-deactivation" onClick = {confirmDeactivation}
              > Yes </button>

              <button className = "no-deactivation" onClick = {() => setShowConfirmation(false)}
              > No </button>
            </div>
          </div>

          )}
          
        {/*Endpoint health and http status*/}
        {selectedEndpoint && (
          <div className="endpoint-health">
            <div className={`endpoint-status ${endpointStatus.toLowerCase().replace(" ", "-")}`}>
              <span className="status-dot"></span>
              <span>{endpointStatus}</span>
            </div>

            <span className="http-code">
              {latestMeasurement?.status_code != null
                ? `HTTP ${latestMeasurement.status_code}`
                : "No HTTP response"}
            </span>

            <span className="last-checked">
              Last checked: {lastChecked}
            </span>
          </div>
        )}
      </div>
      
      {/*Inactive endpoints box*/}
      <section className="inactive-endpoints">
        <h2>Inactive Endpoints</h2>

        {inactiveEndpoints.length === 0 ? (
          <p className="no-inactive-endpoints">
            No inactive endpoints.
          </p>
        ) : (
          <div className="inactive-endpoints-list">
            {inactiveEndpoints.map(endpoint => (
              <div className="inactive-endpoint-card" key={endpoint.endpoint_id}>
                <span>{endpoint.url}</span>

                <button
                  className="reactivate-button"
                  onClick={() => reactivateEndpoint(endpoint.endpoint_id)}
                >
                  Reactivate
                </button>
              </div>
            ))}
          </div>
        )}
      </section>

      {/*All stat cards section*/}
      {stats && (
        <section className="statistics">
          <h2>Endpoint Statistics</h2>
          <div className="stats-grid">
            <div className="stat-card">
              <h3>Average Response Time</h3>
              <p>{stats.average_response} ms</p>
            </div>

            <div className="stat-card">
              <h3>Total Checks</h3>
              <p>{stats.total_checks}</p>
            </div>

            <div className="stat-card">
              <h3>Successful Checks</h3>
              <p>{stats.successful_checks}</p>
            </div>

            <div className="stat-card">
              <h3>Success Rate</h3>
              <p>{stats.success_rate}</p>
            </div>
            <div className="stat-card">
              <h3>24-Hour Uptime</h3>
              <p>
                {uptime?.uptime_24h !== null && uptime?.uptime_24h !== undefined
                  ? `${uptime.uptime_24h}%`
                  : "N/A"}
              </p>
            </div>

            <div className="stat-card">
              <h3>7-Day Uptime</h3>
              <p>
                {uptime?.uptime_7d !== null && uptime?.uptime_7d !== undefined
                  ? `${uptime.uptime_7d}%`
                  : "N/A"}
              </p>
            </div>

           <button className="stat-card" onClick={() => navigate("/anomalies/"+selectedEndpoint)}>
                <h3>Anomalies Found</h3>
                <p>{stats.anomaly_value}</p>
            </button> 
          </div>
        </section>
      )}

      {/*Recent 100 measurements graph*/}
      {selectedEndpoint && (
        <section className="chart-section">
          <div className="chart-header">
            <h2>Response Time History</h2>
            <p>Endpoint response time over time</p>
          </div>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid
                  stroke="#334155"
                  strokeDasharray="3 3"
                />

                <XAxis
                  dataKey="time"
                  stroke="#94a3b8"
                />

                <YAxis
                  stroke="#94a3b8"
                />

                <Tooltip
                  contentStyle={{
                    backgroundColor: "#1e293b",
                    border: "1px solid #334155",
                    borderRadius: "8px"
                  }}
                />

                <Line
                  type="monotone"
                  dataKey="response_ms"
                  stroke="#38bdf8"
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </section>
      )}

      {/*Recent measurements dropdown*/}
      {selectedEndpoint && (
        <section className="measurements-section">
          <button
            className="measurements-toggle"
            onClick={() => setShowMeasurements(prev => !prev)}
            aria-expanded={showMeasurements}
          >
            Recent Measurements {showMeasurements ? "▲" : "▼"}
          </button>

          {showMeasurements && (
            <div className="measurements-list">
              {measurements.map(measurement => (
                <p key={measurement.measurement_id}>
                  {measurement.timestamp}: {measurement.response_ms} ms
                </p>
              ))}
            </div>
          )}
        </section>
      )} 

      {/*Date selection dropdown*/}
      {selectedEndpoint && (
        <section className="date-section">
          <button
            className="date-toggle"
            onClick={() => setShowDates(prev => !prev)}
            aria-expanded={showDates}
          >
            Dates {showDates ? "▲" : "▼"}
          </button>

          {showDates && (
            <div className="dates-list">
              {dates.map(date => (
                <button
                  key={date}
                  onClick={() => setSelectedDate(date)}
                >
                  {date}
                </button>
              ))}
            </div>
          )}
        </section>
      )}
      </main>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home/>}/>
      <Route path="/anomalies/:id" element={<Inspect/>} />
    </Routes>
  )
}