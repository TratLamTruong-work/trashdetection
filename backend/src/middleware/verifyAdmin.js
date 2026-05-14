export const verifyAdmin = (req, res, next) => {
  if (!req.userInfo) {
    return res.status(401).json({
      success: false,
      message: "Unauthorized"
    });
  }

  if (req.userInfo.role !== "admin") {
    return res.status(403).json({
      success: false,
      message: "Admin only"
    });
  }

  next();
};