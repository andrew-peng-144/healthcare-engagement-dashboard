import { useEffect, useState } from "react";
import styles from "./MessagesTable.module.css";

// type Message = {
//   id: string,
//   physician_id: string,
//   channel: string,
//   direction: string,
//   timestamp: string,
//   message_text: string,
//   campaign_id: string,
//   topic: string,
//   compliance_tag: string,
//   sentiment: string,
//   delivery_status: string,
//   response_latency_sec: string
// }

export function MessagesTable() {
  const [data, setData] = useState<any[]>();
  const [filterQuery, setFilterQuery] = useState("");

  useEffect(() => {
    async function fetchMessages() {
      try {
        const res = await fetch(`/messages?physician_id=${filterQuery}`); // backend and frontend on same server
        const data = await res.json();
        setData(data['messages']);
      } catch (err) {
        console.error("Error calling API: ", err);
      }
    }

    fetchMessages();
  }, [filterQuery]); // run every time filterQuery changes

  // console.log(data)
  // if (!data || data.length === 0) {
  //   return <div>No data</div>;
  // }

  // Handler for button click
  const callClassify = async (messageId: string) => {
    try {
      const res = await fetch(`/classify/${messageId}`, {
        method: "POST"
      });
      const classify_result_json = await res.json();
      console.log(classify_result_json)
      // Update state
      setData(prevData =>
        prevData!.map(message =>
          message.id === messageId ? { ...message, compliance_policy_id: classify_result_json['compliance_policy_id'] } : message
        )
      );
      console.log("Classify result: ", classify_result_json);
    } catch (err) {
      console.error("Error calling API: ", err);
    }
  };

  const column_names = ['id', 'physician_id', 'message_text', 'timestamp', 'topic', 'sentiment', 'compliance_policy_id']

  return (
    <div>
      <input
        className={styles.filterBar}
        placeholder="Filter"
        value={filterQuery}
        onChange={e => setFilterQuery(e.target.value)}
      />
      <table className={styles.table}>
        <thead>
          <tr>
            {column_names.map(col => (
              <th>{col}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data && data.length > 0 ? (
            data.map((row) => (
              <tr key={row.id /* key = message ID */}>
                {column_names.map(col => {
                  // Show Classify button when compliance_policy_id does not exist.
                  if (col == "compliance_policy_id" && !row[col]) {
                    return  <td>
                              <button onClick={() => callClassify(row.id)}>Classify</button>
                            </td>
                  } else {
                    return <td>{row[col]}</td>
                  }
                })}
              </tr>
            ))
          ) : (
            <tr>
              <td>
                No results
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
