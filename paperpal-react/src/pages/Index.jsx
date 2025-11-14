import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { 
  FaMicroscope, 
  FaSearch, 
  FaUpload, 
  FaBook, 
  FaFileAlt, 
  FaTags, 
  FaDatabase, 
  FaClock,
  FaUser,
  FaGlobe,
  FaCopy,
  FaFilePdf,
  FaDownload,
  FaStar,
  FaJournalWhills,
  FaArrowRight
} from 'react-icons/fa';

const StatsCard = ({ title, value, icon: Icon, bgColor, textColor }) => (
  <div className={`${bgColor} ${textColor} rounded-lg p-6 shadow-lg hover:shadow-xl transition-shadow`}>
    <div className="flex justify-between items-center">
      <div>
        <h3 className="text-2xl font-bold mb-1">{value}</h3>
        <p className="text-sm opacity-90">{title}</p>
      </div>
      <Icon className="text-3xl opacity-80" />
    </div>
  </div>
);

const QuickActionCard = ({ title, description, icon: Icon, color, to }) => (
  <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg hover:shadow-xl transition-all duration-200 hover:-translate-y-1">
    <div className="text-center">
      <Icon className={`text-5xl ${color} mb-4 mx-auto`} />
      <h5 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white">{title}</h5>
      <p className="text-gray-600 dark:text-gray-300 mb-4">{description}</p>
      <Link 
        to={to}
        className={`inline-flex items-center px-4 py-2 rounded-md font-medium transition-colors ${
          color === 'text-blue-500' ? 'bg-blue-500 hover:bg-blue-600 text-white' :
          color === 'text-green-500' ? 'bg-green-500 hover:bg-green-600 text-white' :
          'bg-blue-500 hover:bg-blue-600 text-white'
        }`}
      >
        <Icon className="mr-2" />
        {title.includes('Search') ? 'Search Now' : 
         title.includes('Upload') ? 'Upload Files' : 
         'View Library'}
      </Link>
    </div>
  </div>
);

const FeatureCard = ({ title, description, icon: Icon, color }) => (
  <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
    <h5 className="flex items-center text-lg font-semibold mb-3 text-gray-900 dark:text-white">
      <Icon className={`${color} mr-3 text-xl`} />
      {title}
    </h5>
    <p className="text-gray-600 dark:text-gray-300">{description}</p>
  </div>
);

const PaperItem = ({ paper }) => (
  <div className="border-b border-gray-200 dark:border-gray-700 py-4 last:border-b-0">
    <div className="flex justify-between items-start mb-2">
      <h6 className="font-medium text-gray-900 dark:text-white mb-1 flex-1">{paper.title}</h6>
      <small className="text-gray-500 ml-4">{paper.date}</small>
    </div>
    
    {paper.authors && (
      <p className="text-gray-600 dark:text-gray-300 text-sm mb-2 flex items-center">
        <FaUser className="mr-2 text-xs" />
        {paper.authors.join(', ')}
        {paper.journal && (
          <>
            <FaJournalWhills className="ml-4 mr-2 text-xs" />
            {paper.journal}
          </>
        )}
      </p>
    )}
    
    <div className="flex flex-wrap gap-2">
      <span className="bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200 px-2 py-1 rounded text-xs">
        {paper.category}
      </span>
      <span className="bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 px-2 py-1 rounded text-xs">
        {paper.source}
      </span>
    </div>
  </div>
);

const Index = () => {
  const [stats, setStats] = useState({
    totalPapers: 0,
    categories: 0,
    recentPapers: []
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Mock data - in a real app, this would be an API call
    setTimeout(() => {
      setStats({
        totalPapers: 127,
        categories: 8,
        recentPapers: [
          {
            id: 1,
            title: "Deep Learning Approaches for Medical Image Analysis",
            authors: ["Smith, J.", "Johnson, A.", "Williams, R."],
            journal: "Medical AI Review",
            category: "Machine Learning",
            source: "IEEE Xplore",
            date: "2024-09-20"
          },
          {
            id: 2,
            title: "Quantum Computing Applications in Cryptography",
            authors: ["Chen, L.", "Davis, M."],
            journal: "Quantum Sciences",
            category: "Computer Science",
            source: "ACM Digital Library",
            date: "2024-09-19"
          },
          {
            id: 3,
            title: "Sustainable Energy Storage Solutions",
            authors: ["Brown, K.", "Taylor, S.", "Anderson, P."],
            journal: "Energy Technology",
            category: "Engineering",
            source: "ScienceDirect",
            date: "2024-09-18"
          }
        ]
      });
      setLoading(false);
    }, 1000);
  }, []);

  return (
    <div className="space-y-8">
      {/* Hero Section */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-800 text-white rounded-lg p-8 md:p-12">
        <div className="flex items-center mb-4">
          <FaMicroscope className="text-4xl mr-4" />
          <h1 className="text-4xl md:text-5xl font-bold">Research Paper Analysis</h1>
        </div>
        <p className="text-xl md:text-2xl mb-6 opacity-90">
          Automated solution for research paper retrieval, extraction, and organization from major digital libraries.
        </p>
        <hr className="my-6 border-blue-400" />
        <p className="text-lg mb-6">
          Search, organize, and analyze research papers from Google Scholar, IEEE Xplore, ACM, ScienceDirect, and PubMed.
        </p>
        <Link 
          to="/search"
          className="inline-flex items-center bg-white text-blue-600 px-6 py-3 rounded-lg font-semibold hover:bg-gray-100 transition-colors"
        >
          <FaSearch className="mr-2" />
          Start Searching
        </Link>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatsCard
          title="Total Papers"
          value={loading ? "..." : stats.totalPapers}
          icon={FaFileAlt}
          bgColor="bg-blue-500"
          textColor="text-white"
        />
        <StatsCard
          title="Categories"
          value={loading ? "..." : stats.categories}
          icon={FaTags}
          bgColor="bg-green-500"
          textColor="text-white"
        />
        <StatsCard
          title="Digital Libraries"
          value="5"
          icon={FaDatabase}
          bgColor="bg-yellow-500"
          textColor="text-black"
        />
        <StatsCard
          title="Recent Uploads"
          value={loading ? "..." : stats.recentPapers.length}
          icon={FaClock}
          bgColor="bg-gray-500"
          textColor="text-white"
        />
      </div>

      {/* Quick Actions */}
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
        <h2 className="text-2xl font-bold mb-6 flex items-center text-gray-900 dark:text-white">
          <FaStar className="mr-3 text-yellow-500" />
          Quick Actions
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <QuickActionCard
            title="Search Papers"
            description="Find research papers from multiple digital libraries using keywords."
            icon={FaSearch}
            color="text-blue-500"
            to="/search"
          />
          <QuickActionCard
            title="Upload PDFs"
            description="Upload research paper PDFs for automatic text extraction and analysis."
            icon={FaUpload}
            color="text-green-500"
            to="/upload"
          />
          <QuickActionCard
            title="My Library"
            description="View, organize, and manage your collection of research papers."
            icon={FaBook}
            color="text-blue-500"
            to="/library"
          />
        </div>
      </div>

      {/* Recent Papers */}
      {stats.recentPapers.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
          <h2 className="text-2xl font-bold mb-6 flex items-center text-gray-900 dark:text-white">
            <FaClock className="mr-3 text-blue-500" />
            Recent Papers
          </h2>
          <div>
            {stats.recentPapers.map((paper) => (
              <PaperItem key={paper.id} paper={paper} />
            ))}
          </div>
          <div className="text-center mt-6">
            <Link 
              to="/library"
              className="inline-flex items-center px-4 py-2 border border-blue-500 text-blue-600 rounded-md hover:bg-blue-50 dark:hover:bg-blue-900 transition-colors"
            >
              <FaArrowRight className="mr-2" />
              View All Papers
            </Link>
          </div>
        </div>
      )}

      {/* Empty State for No Papers */}
      {stats.recentPapers.length === 0 && !loading && (
        <div className="bg-white dark:bg-gray-800 rounded-lg p-12 text-center shadow-lg">
          <FaFileAlt className="text-6xl text-gray-300 dark:text-gray-600 mb-4 mx-auto" />
          <h4 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white">No Papers Yet</h4>
          <p className="text-gray-600 dark:text-gray-300 mb-6">
            Start by searching for papers or uploading PDF files to build your research library.
          </p>
          <div className="space-x-4">
            <Link 
              to="/search"
              className="inline-flex items-center bg-blue-500 text-white px-6 py-2 rounded-md hover:bg-blue-600 transition-colors"
            >
              <FaSearch className="mr-2" />
              Search Papers
            </Link>
            <Link 
              to="/upload"
              className="inline-flex items-center bg-green-500 text-white px-6 py-2 rounded-md hover:bg-green-600 transition-colors"
            >
              <FaUpload className="mr-2" />
              Upload PDFs
            </Link>
          </div>
        </div>
      )}

      {/* Key Features */}
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
        <h2 className="text-2xl font-bold mb-6 flex items-center text-gray-900 dark:text-white">
          <FaStar className="mr-3 text-yellow-500" />
          Key Features
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <FeatureCard
            title="Multi-Library Search"
            description="Search across Google Scholar, IEEE Xplore, ACM, ScienceDirect, and PubMed simultaneously."
            icon={FaGlobe}
            color="text-blue-500"
          />
          <FeatureCard
            title="Duplicate Detection"
            description="Automatically identify and remove duplicate papers from your search results."
            icon={FaCopy}
            color="text-yellow-500"
          />
          <FeatureCard
            title="PDF Processing"
            description="Upload PDFs and extract key sections including title, abstract, and keywords automatically."
            icon={FaFilePdf}
            color="text-red-500"
          />
          <FeatureCard
            title="Data Export"
            description="Export your organized research data to CSV or Excel formats for further analysis."
            icon={FaDownload}
            color="text-green-500"
          />
        </div>
      </div>
    </div>
  );
};

export default Index;