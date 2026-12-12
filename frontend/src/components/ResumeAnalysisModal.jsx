import React from 'react';
import { X, User, Briefcase, GraduationCap, Code, Award, CheckCircle } from 'lucide-react';
import { motion } from 'framer-motion';

const ResumeAnalysisModal = ({ resumeData, onClose }) => {
  if (!resumeData) return null;

  const parsed = resumeData.parsed_data || {};
  const personalInfo = parsed.personal_info || {};

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        exit={{ opacity: 0, scale: 0.95 }}
        className="bg-white rounded-2xl shadow-2xl w-full max-w-3xl max-h-[90vh] overflow-y-auto"
      >
        <div className="sticky top-0 bg-white border-b border-gray-100 p-6 flex justify-between items-center z-10">
          <div>
            <h3 className="text-xl font-bold text-gray-900">Resume Analysis Report</h3>
            <p className="text-sm text-gray-500">{resumeData.filename}</p>
          </div>
          <button onClick={onClose} className="p-2 text-gray-400 hover:text-gray-600 rounded-lg">
            <X size={20} />
          </button>
        </div>

        <div className="p-8 space-y-8">
          {/* Header Info */}
          <div className="flex items-center space-x-4 bg-indigo-50 p-6 rounded-2xl">
            <div className="bg-indigo-600 text-white p-4 rounded-xl">
              <User size={32} />
            </div>
            <div>
              <h4 className="text-lg font-bold text-gray-900">{personalInfo.full_name || 'Name Extracted'}</h4>
              <p className="text-sm text-gray-600">{personalInfo.email || 'No email specified'} • {personalInfo.phone || 'No phone'}</p>
              {personalInfo.summary && <p className="mt-2 text-sm text-gray-700 italic">"{personalInfo.summary}"</p>}
            </div>
          </div>

          {/* Technical Skills */}
          {parsed.technical_skills && parsed.technical_skills.length > 0 && (
            <div>
              <h4 className="flex items-center text-md font-bold text-gray-900 mb-3">
                <Code className="mr-2 text-indigo-600" size={18} /> Technical Skills
              </h4>
              <div className="flex flex-wrap gap-2">
                {parsed.technical_skills.map((skill, index) => (
                  <span key={index} className="px-3 py-1 bg-gray-100 text-gray-800 rounded-lg text-sm font-medium">
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Experience */}
          {parsed.experience && parsed.experience.length > 0 && (
            <div>
              <h4 className="flex items-center text-md font-bold text-gray-900 mb-4">
                <Briefcase className="mr-2 text-indigo-600" size={18} /> Experience History
              </h4>
              <div className="space-y-4">
                {parsed.experience.map((exp, index) => (
                  <div key={index} className="border-l-2 border-indigo-500 pl-4 py-1">
                    <h5 className="font-bold text-gray-900">{exp.title}</h5>
                    <p className="text-sm text-gray-600 font-medium">{exp.company} • {exp.duration}</p>
                    {exp.description && <p className="text-sm text-gray-500 mt-1">{exp.description}</p>}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Education */}
          {parsed.education && parsed.education.length > 0 && (
            <div>
              <h4 className="flex items-center text-md font-bold text-gray-900 mb-4">
                <GraduationCap className="mr-2 text-indigo-600" size={18} /> Education
              </h4>
              <div className="space-y-2">
                {parsed.education.map((edu, index) => (
                  <div key={index} className="bg-gray-50 p-4 rounded-xl">
                    <h5 className="font-bold text-gray-900">{edu.degree}</h5>
                    <p className="text-sm text-gray-600">{edu.institution} ({edu.year})</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </motion.div>
    </div>
  );
};

export default ResumeAnalysisModal;