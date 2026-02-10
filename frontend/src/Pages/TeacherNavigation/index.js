// The TeacherNavigation component renders the teacher's view, displaying a map of learners and resources via the TeacherMap. 
// It fetches and manages course-specific data, including enrolled learners, modules, and topics. The component also handles 
// displaying learner activity, showing/hiding a learner's polyline, and provides options to add new resources and quizzes to the course.
import React, { useEffect, useRef, useState } from "react";
import ClusterTable from "../../Components/ClusterTable";

import {
    colStyleLeft,
    completeHeaderStyle,
    containerStyle,
    dropdownSectionStyle,
    headerStyle,
    titleSectionStyle,
    BootstrapDialog,

} from "../../Components/Dashboard";
import LetterAvatar from "../../Components/LetterAvatar";
import TeacherMap from "./components/TeacherMap";
import { getResponseGet } from "../../lib/utils";
import Activity from "./components/Activity";
import { useNavigate } from "react-router-dom";
import { Button } from "react-bootstrap";
import AddResource from "./components/AddResource";
import DialogTitle from '@mui/material/DialogTitle';
import CloseIcon from '@mui/icons-material/Close';
import IconButton from '@mui/material/IconButton';
import DialogContent from '@mui/material/DialogContent';
// import PolylineChart from "./PolylineChart";
import PolylineChart from "../../Components/PolylineChart";
import { local } from "d3";
import AddExitPoint from "./components/AddExitPoint";

const TeacherNavigation = ({
    setIsLoggedIn,
    courseId,
    setCourseId,
    topicData,
    setTopicData,
    setEnrolledPolylines,
    colStyleRight,
}) => {
    const navigate = useNavigate();
    const activitiesState = useState([]);

    const [showSummary, setShowSummmary] = useState(false);
    const [show, setShow] = useState(false);
    const [target, setTarget] = useState(null);
    const ref = useRef(null);
    const learnerId = localStorage.getItem("learner_id");
    var resetMap = [false];
    const [enrolledCourses, setEnrolledCourses] = useState([]);
    // const [enrolledPolylines, setEnrolledPolylines] = useState([]);
    const [enrolledLearner, setEnrolledLearner] = useState({});
    const [course, setCourse] = useState({});
    const [enrolledLearnersByCourse, setEnrolledLearnersByCourse] = useState({});
    const [moduleData, setModuleData] = useState([]);
    const [enrollId, setEnrollId] = useState(null);
    const [enrollPolyline, setEnrollPolyline] = useState([]);
    const [selectedTopicId, setSelectedTopicId] = useState(null);
    const [highlightedCluster, setHighlightedCluster] = useState(null);
    // console.log("enrollId is ", JSON.parse(localStorage.getItem("currentLearner"))?.enroll_id);
    console.log("enrolledLearner: ", enrolledLearner);
    // console.log("currentLearner in index.js is : ", JSON.parse(localStorage.getItem("currentLearner")));
    const currLearner = JSON.parse(localStorage.getItem("currentLearner"));
    console.log("currLearner.polyline: ", currLearner?.polyline);


    console.log("enrollPolyLine of enrolled learner", currLearner?.polyline);

    const [open, setOpen] = useState(false);
    const svgRef = useRef(null);
    const zoomRef = useRef(null);
    const [showPoly, setShowPoly] = useState(false);
    const [summary, setSummary] = useState("");

    const learnerPosState = useState([]);
    const [prevPos, setPrevPos] = useState(null);

    const [openPoly, setOpenPoly] = useState(false);
    const [learnersRefresh, setLearnersRefresh] = useState(false);

    const [addResVisible, setAddResVisible] = useState(false);
    const [addExitVisible, setAddExitVisible] = useState(false);
    const [resNeedReload, setResNeedReload] = useState(false);

    const handleClickOpen = () => {
        setOpenPoly(true);
    };

    const handleClose = () => {
        setOpenPoly(false);
    };

    const handleCourseClick = (id) => {
        setCourseId(id);
        window.location.reload();
    };

    const loadModuleData = async (courseId) => {
        const response = await getResponseGet(`/moduleData/${courseId}`);
        if (response) {
            setModuleData(response.data);
            // console.log("this is the module data", response.data);
        }
    };
    const loadTopicData = async (courseId) => {
        const response = await getResponseGet(`/topics/${courseId}`);
        if (response) {
            setTopicData(response.data);
            // Auto-select first topic if available and none selected
            if (response.data && response.data.length > 0 && !selectedTopicId) {
                setSelectedTopicId(response.data[0].id);
            }
        }
    };

    const loadEnrollData = async (learnerId) => {
        const response = await getResponseGet(
            `enrolledLearner/${learnerId}/${courseId}`
        );
        if (response?.data) {
            setEnrolledLearner(response.data);
            setEnrollPolyline(currLearner?.polyline);
            if (response.data.x_coordinate && response.data.y_coordinate) {
                learnerPosState[1]([
                    Number(response.data.x_coordinate),
                    Number(response.data.y_coordinate),
                ]);
            }
        } else {
            console.error("Failed to fetch enrolled learner data", response);
        }
    };

    const loadEnrollersBycourse = async (courseId) => {
        const response = await getResponseGet(
            `enrolledLearnersByCourse/${courseId}`
        );
        if (response?.data) {
            setEnrolledLearnersByCourse(response.data);
            console.log("All Enrolled Learners", response.data);
        } else {
            console.error("Failed to fetch enrolled learners", response);
        }
    };

    const loadEnrolledCourses = async (learnerId) => {
        const response = await getResponseGet(`enrolledCourses/${learnerId}`);
        if (response?.data) {
            setEnrolledCourses(response.data);
        } else {
            console.error("Failed to fetch enrolled courses", response);
        }
    };

    const loadEnrolledPolylines = async (id) => {
        if (!id) {
            console.log("id not found");
            return;
        }
        const response = await getResponseGet(`enrolledPolylines/${id}`);
        if (response?.data) {
            setEnrolledPolylines(response.data);
            setEnrollPolyline(currLearner?.polyline);
        } else {
            console.error("Could not load learner polyline!", response);
        }
    };

    const loadCourse = async (courseId) => {
        const response = await getResponseGet(`course/${courseId}`);
        if (response?.data) {
            setCourse(response.data);
        } else {
            console.error("Failed to fetch the course", response);
        }
    };

    const loadActivityData = async (enrollId) => {
        const response = await getResponseGet(`activities/${enrollId}`);
        if (response?.data) {
            activitiesState[1](response.data);
        } else {
            console.error("Failed to fetch activities data", response);
        }
    };

    useEffect(() => {
        loadModuleData(courseId);
        loadTopicData(courseId);
        loadEnrollersBycourse(courseId);
        loadCourse(courseId);
    }, [courseId]);

    useEffect(() => {
        if (learnerId) {
            loadEnrolledCourses(learnerId);
            loadEnrollData(learnerId);
        }
    }, [learnerId]);

    useEffect(() => {
        if (enrollId) {
            loadEnrolledPolylines(enrollId);
        }
    }, [enrollId]);

    useEffect(() => {
        if (learnersRefresh) {
            loadEnrollersBycourse(courseId);
            setLearnersRefresh(false);
        }
    }, [learnersRefresh]);

    const handleSummaryClose = (event) => {
        setShowSummmary(false);
        setOpen(true);
    };

    const handleCloseAlert = (event, reason) => {
        if (reason === "clickaway") {
            return;
        }
        setOpen(false);
    };

    function handleSummaryClick(event) {
        setShowSummmary((curr) => !curr);
        setTarget(event.target);
    }

    return (
      <>
        <div style={containerStyle}>
          <div style={completeHeaderStyle}>
            <div className="header" style={headerStyle}>
              <Button
                onClick={() => {
                  localStorage.removeItem("type");
                  navigate("/dashboard");
                }}
              >
                <i className="fa fa-chevron-left"></i>
              </Button>

              <div style={titleSectionStyle}>
                <h1>{course.name} </h1>
              </div>

              <div style={{ flexGrow: 1 }} />

              <div>
                <LetterAvatar setIsLoggedIn={setIsLoggedIn} />
                <h6>{localStorage.getItem("name")}</h6>
              </div>
            </div>
            <span style={{ fontSize: "12px" }} id="description" className="">
              {course.description}
            </span>
          </div>
          <div
            style={{
              display: "flex",
              justifyContent: "flex-end",
              padding: "8px",
              gap: "8px",
            }}
          >
            <Button
              onClick={() => {
                setAddResVisible(true);
              }}
            >
              Add Resource
            </Button>
            <Button
              onClick={() => {
                setAddExitVisible(true);
              }}
            >
              Add Exit Point
            </Button>
            <Button
              onClick={() => {
                sessionStorage.setItem("course_id", courseId);
                navigate("/create-quiz");
              }}
            >
              Add New Quiz
            </Button>
          </div>
          


          {/* Top Row: Map (Full Width) */}
          <div style={{ display: "flex", flexDirection: "column", width: "100%", padding: "10px" }}>
             <div id="learner-map" style={{ width: "100%", height: "500px", marginBottom: "20px" }}>
              <TeacherMap
                activitiesState={activitiesState}
                learnerPosState={learnerPosState}
                svgRef={svgRef}
                zoomRef={zoomRef}
                enrollId={enrolledLearner?.enroll_id}
                enrolledLearnersByCourse={enrolledLearnersByCourse}
                courseId={courseId}
                needsReload={resNeedReload}
                selectedTopicId={selectedTopicId}
                setSelectedTopicId={setSelectedTopicId}
                highlightedCluster={highlightedCluster}
              />
            </div>
          </div>

          {/* Bottom Row: Clusters (Left) & Activity (Right) */}
          <div style={{ display: "flex", padding: "0 20px 40px 20px", gap: "20px", borderTop: "1px solid #eee" }}>
            
            {/* Left Column: Cohort Insights */}
            <div style={{ flex: "2", minWidth: "0" }}>
                <h3 style={{ marginTop: "30px", fontWeight: 700, color: "#2c3e50" }}>Cohort Insights</h3>
                <p style={{ color: "#7f8c8d", fontSize: "0.95rem" }}>
                    Analyze learner grouping, core concepts, and top-performing themes across the course.
                </p>
                <ClusterTable
                    courseId={courseId}
                    topicId={selectedTopicId}
                    onHighlightCluster={(cluster) => {
                        console.log("Teacher highlighting cluster:", cluster);
                        setHighlightedCluster(cluster);
                        window.scrollTo({ top: 0, behavior: 'smooth' });
                    }}
                />
            </div>

            {/* Right Column: Learning Journey & Actions */}
            <div style={{ flex: "1", minWidth: "300px", borderLeft: "1px solid #eee", paddingLeft: "20px" }}>
                <h3 style={{ marginTop: "30px", fontWeight: 700, color: "#2c3e50" }}>Activity & Actions</h3>
                
                {activitiesState[0].length > 0 && (
                <div style={{ ...dropdownSectionStyle, marginBottom: "20px" }}>
                  <Button onClick={() => setOpenPoly((curr) => !curr)} style={{ marginBottom: "10px" }}>
                    See polyline
                  </Button>
                  <BootstrapDialog
                    onClose={handleClose}
                    aria-labelledby="customized-dialog-title"
                    open={openPoly}
                  >
                    <DialogTitle sx={{ m: 0, p: 2 }} id="customized-dialog-title">
                      Learner Polyline
                    </DialogTitle>
                    <IconButton
                      aria-label="close"
                      onClick={handleClose}
                      sx={(theme) => ({
                        position: "absolute",
                        right: 8,
                        top: 8,
                        color: theme.palette.grey[500],
                      })}
                    >
                      <CloseIcon />
                    </IconButton>
                    <DialogContent>
                      {currLearner?.polyline ? (
                        <PolylineChart
                          polyline={enrollPolyline}
                          topicData={topicData}
                        />
                      ) : (
                        <div>Could not load learner polyline!</div>
                      )}
                    </DialogContent>
                  </BootstrapDialog>
                  <Button onClick={() => navigate("/polylines-list")}>
                    Polylines List
                  </Button>
                </div>
              )}
              
              <Activity
                activitiesState={activitiesState}
                enrolledLearnersByCourse={enrolledLearnersByCourse}
                setLearnersRefresh={setLearnersRefresh}
              />
            </div>

          </div>
          <AddResource
            show={addResVisible}
            onHide={() => setAddResVisible(false)}
            courseId={courseId}
            onSuccess={() => setResNeedReload(true)}
          />
          <AddExitPoint
            show={addExitVisible}
            onHide={() => setAddExitVisible(false)}
            courseId={courseId}
            onSuccess={() => setResNeedReload(true)}
          />
        </div>
      </>
    );
};

export default TeacherNavigation;
