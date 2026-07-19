import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import client from '../api/client';

function StudentsList() {
  const [students, setStudents] = useState([]);
  const [search, setSearch] = useState('');

  useEffect(() => {
    client.get('/students/', { params: { search } }).then((res) => setStudents(res.data));
  }, [search]);

  return (
    <div>
      <h2>Students</h2>
      <input
        placeholder="Search by name..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
      />
      <table border="1" cellPadding="6">
        <thead>
          <tr><th>Admission No</th><th>Name</th><th>Class</th><th>Section</th><th>DOB</th><th>Average</th></tr>
        </thead>
        <tbody>
          {students.map((s) => (
            <tr key={s.admission_no}>
              <td><Link to={`/students/${s.admission_no}`}>{s.admission_no}</Link></td>
              <td>{s.name}</td>
              <td>{s.student_class}</td>
              <td>{s.section}</td>
              <td>{s.dob}</td>
              <td>{s.average ?? 'N/A'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default StudentsList;