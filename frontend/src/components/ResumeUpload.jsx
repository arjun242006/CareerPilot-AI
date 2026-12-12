import React, { useState, useRef } from 'react';
import { Upload, X, CheckCircle, AlertCircle, FileText, Loader2 } from 'lucide-react';
import api from '../services/api';
import { motion, AnimatePresence } from 'framer-motion';

const ResumeUpload = ({ onUploadSuccess, onClose }) => {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [status, setStatus] = useState('idle'); // idle, uploading, success, error
  const [error, setError] = useState('');
  const [parsedData, setParsedData] = useState(null);
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      if (selectedFile.size > 10 * 1024 * 1024) {
        setError('File size exceeds 10MB limit.');
        return;
      }
      const ext = selectedFile.name.split('.').pop().toLowerCase();
      if (!['pdf', 'docx'].includes(ext)) {
        setError('Only PDF and DOCX files are allowed.');
        return;
      }
      setFile(selectedFile);
      setError('');
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    setStatus('uploading');
    setError('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await api.post('/resumes/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setParsedData(response.data);
      setStatus('success');
      if (onUploadSuccess) onUploadSuccess(response.data);
    } catch (err) {
      setStatus('error');
      setError(err.response?.data?.detail || 'Failed to upload resume. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  const reset = () => {
    setFile(null);
    setStatus('idle');
    setError('');
    setParsedData(null);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <motion.div
        initial={{ opacity: 0, scale: 0.95, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.95, y: 20 }}
        className="bg-white rounded-2xl shadow-2xl w-full max-w-lg overflow-hidden"
      >
        <div className="px-6 py-4 border-b border-gray-100 flex justify-between items-center bg-indigo-50">
          <h3 className="text-xl font-bold text-indigo-900">Upload Your Resume</h3>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 transition-colors">
            <X size={24} />
          </button>
        </div>

        <div className="p-8">
          {status === 'idle' && (
            <div
              onClick={() => fileInputRef.current?.click()}
              className={`
                border-2 border-dashed rounded-xl p-10 flex flex-col items-center justify-center cursor-pointer transition-all
                ${file ? 'border-indigo-500 bg-indigo-50' : 'border-gray-300 hover:border-indigo-400 hover:bg-gray-50'}
              `}
            >
              <input
                type="file"
                ref={fileInputRef}
                onChange={handleFileChange}
                className="hidden"
                accept=".pdf,.docx"
              />

              {file ? (
                <>
                  <FileText size={48} className="text-indigo-600 mb-4" />
                  <p className="text-lg font-medium text-gray-900 mb-1">{file.name}</p>
                  <p className="text-sm text-gray-500">{(file.size / (1024 * 1024)).toFixed(2)} MB</p>
                  <button
                    onClick={(e) => { e.stopPropagation(); reset(); }}
                    className="mt-4 text-sm text-red-600 hover:text-red-700 font-medium"
                  >
                    Remove and try another
                  </button>
                </>
              ) : (
                <>
                  <div className="w-16 h-16 bg-indigo-100 rounded-full flex items-center justify-center mb-4">
                    <Upload size={32} className="text-indigo-600" />
                  </div>
                  <p className="text-lg font-medium text-gray-900 mb-1">Click to upload or drag and drop</p>
                  <p className="text-sm text-gray-500">PDF or DOCX (max. 10MB)</p>
                </>
              )}
            </div>
          )}

          {status === 'uploading' && (
            <div className="py-12 flex flex-col items-center justify-center">
              <Loader2 size={64} className="text-indigo-600 animate-spin mb-6" />
              <h4 className="text-xl font-semibold text-gray-900 mb-2">Analyzing Resume...</h4>
              <p className="text-gray-500 text-center px-8">
                Our AI is extracting your skills, experience, and education to build your career profile.
              </p>
            </div>
          )}

          {status === 'success' && (
            <div className="py-8 flex flex-col items-center justify-center text-center">
              <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mb-6">
                <CheckCircle size={48} className="text-green-600" />
              </div>
              <h4 className="text-2xl font-bold text-gray-900 mb-2">Analysis Complete!</h4>
              <p className="text-gray-600 mb-8">
                We've successfully parsed your resume. Your profile is now being updated with your information.
              </p>
              <button
                onClick={onClose}
                className="w-full py-3 px-4 bg-indigo-600 hover:bg-indigo-700 text-white font-bold rounded-xl transition-all shadow-lg shadow-indigo-200"
              >
                Go to Dashboard
              </button>
            </div>
          )}

          {status === 'error' && (
            <div className="py-8 flex flex-col items-center justify-center text-center">
              <div className="w-20 h-20 bg-red-100 rounded-full flex items-center justify-center mb-6">
                <AlertCircle size={48} className="text-red-600" />
              </div>
              <h4 className="text-2xl font-bold text-gray-900 mb-2">Upload Failed</h4>
              <p className="text-red-600 mb-8">{error}</p>
              <button
                onClick={reset}
                className="w-full py-3 px-4 bg-gray-900 hover:bg-black text-white font-bold rounded-xl transition-all"
              >
                Try Again
              </button>
            </div>
          )}

          {error && status === 'idle' && (
            <div className="mt-4 flex items-center text-red-600 text-sm font-medium">
              <AlertCircle size={16} className="mr-2" />
              {error}
            </div>
          )}

          {status === 'idle' && file && (
            <button
              onClick={handleUpload}
              disabled={uploading}
              className="w-full mt-8 py-4 px-4 bg-indigo-600 hover:bg-indigo-700 text-white font-bold rounded-xl transition-all shadow-lg shadow-indigo-200 flex items-center justify-center"
            >
              {uploading ? <Loader2 size={20} className="animate-spin mr-2" /> : <Upload size={20} className="mr-2" />}
              Analyze My Career
            </button>
          )}
        </div>
      </motion.div>
    </div>
  );
};

export default ResumeUpload;