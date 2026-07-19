import { useState, useEffect } from 'react';
import client from '../api/client';

function Summary() {
  const [data, setData] = useState(null);

  useEffect(() => {
    client.get('/summary/').then((res) => setData(res.data));
  }, []);

  if (!data) return <p>Loading...</p>;

  return (
    <div>
      <h2>Class Summary</h2>
      <table border="1" cellPadding="6">
        <thead><tr><th>Subject</th><th>Average</th></tr></thead>
        <tbody>
          {Object.entries(data.subject_averages).map(([subject, avg]) => (
            <tr key={subject}><td>{subject}</td><td>{avg}</td></tr>
          ))}
        </tbody>
      </table>
      <p style={{ marginTop: '1rem' }}>
        <strong>Top Student:</strong> {data.top_student.name} ({data.top_student.admission_no}) — {data.top_student.total} marks
      </p>
    </div>
  );
}

export default Summary;