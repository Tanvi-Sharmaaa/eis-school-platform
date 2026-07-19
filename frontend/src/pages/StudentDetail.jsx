import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import client from '../api/client';

function StudentDetail() {
  const { admissionNo } = useParams();
  const [student, setStudent] = useState(null);
  const [subject, setSubject] = useState('');
  const [marks, setMarks] = useState('');
  const [message, setMessage] = useState('');

  const fetchStudent = () => {
    client.get(`/students/${admissionNo}/`).then((res) => setStudent(res.data));
  };

  useEffect(() => {
    fetchStudent();
  }, [admissionNo]);

  const submitCorrection = (e) => {
    e.preventDefault();
    client
      .post('/marks/corrections/', {
        admission_no: admissionNo,
        subject,
        marks: parseInt(marks, 10),
      })
      .then(() => {
        setMessage('Correction applied successfully');
        setSubject('');
        setMarks('');
        fetchStudent(); // refresh to show updated mark/total/average
      })
      .catch((err) => {
        setMessage(err.response?.data?.error || 'Correction failed');
      });
  };

  if (!student) return <p>Loading...</p>;

  return (
    <div>
      <Link to="/">← Back</Link>
      <h2>{student.name} ({student.admission_no})</h2>
      <p>Class: {student.student_class} - {student.section} | DOB: {student.dob}</p>
      <table border="1" cellPadding="6">
        <thead><tr><th>Subject</th><th>Marks</th></tr></thead>
        <tbody>
          {student.marks.map((m) => (
            <tr key={m.subject}>
              <td>{m.subject}</td>
              <td>{m.marks_obtained ?? 'Absent'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p><strong>Total:</strong> {student.total} | <strong>Average:</strong> {student.average}</p>

      <h3>Submit Correction</h3>
      <form onSubmit={submitCorrection}>
        <select value={subject} onChange={(e) => setSubject(e.target.value)} required>
          <option value="">Select subject</option>
          <option value="Maths">Maths</option>
          <option value="English">English</option>
          <option value="Science">Science</option>
          <option value="Hindi">Hindi</option>
          <option value="Social Science">Social Science</option>
        </select>
        <input
          type="number"
          placeholder="Marks (0-100)"
          value={marks}
          onChange={(e) => setMarks(e.target.value)}
          required
        />
        <button type="submit">Submit</button>
      </form>
      {message && <p>{message}</p>}
    </div>
  );
}

export default StudentDetail;